// Hands for tests/window.py: loaded into the real `edit-window` program, it keeps the window behind all
// others, never makes the program active, and sends it true key, mouse and scroll events.
// EDIT_HANDS names a file with one step a line. Pictures are taken of this window only.
#import <AppKit/AppKit.h>
#import <Metal/Metal.h>
#import <QuartzCore/QuartzCore.h>
#import <objc/runtime.h>

static NSWindow *win; static NSMutableArray<NSString *> *steps; static NSUInteger at; static NSPoint last; static double began;
static double ms(void) { return CACurrentMediaTime() * 1000.0; }
static void swap(Class c, SEL s, id block) { Method m = class_getInstanceMethod(c, s); if (m) class_replaceMethod(c, s, imp_implementationWithBlock(block), method_getTypeEncoding(m)); }
static NSPoint spot(double x, double y) { return NSMakePoint(x, win.contentView.bounds.size.height - y); }
static void mouse(NSEventType t, double x, double y, int clicks, NSEventModifierFlags f) {
    last = spot(x, y);
    [NSApp postEvent:[NSEvent mouseEventWithType:t location:last modifierFlags:f timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:win.windowNumber context:nil eventNumber:0 clickCount:clicks pressure:1] atStart:NO];
}
// Where a letter lies on a US keyboard.
static unsigned short key_of(NSString *c) {
    static const char *at = "asdfhgzxcv\0bqweryt123465=97-80]ou[ip\0lj'k;\\,/nm.";
    unichar x = [c.lowercaseString characterAtIndex:0];
    for (int i = 0; i < 48; i++) if (at[i] == x) return i;
    return x == ' ' ? 49 : x == '+' ? 24 : 0;
}
static void press(unsigned short code, NSEventModifierFlags f, NSString *c, NSString *plain) {
    NSEvent *e = [NSEvent keyEventWithType:NSEventTypeKeyDown location:NSZeroPoint modifierFlags:f timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:win.windowNumber context:nil characters:c charactersIgnoringModifiers:plain isARepeat:NO keyCode:code];
    [NSApp postEvent:e atStart:NO];
    [NSApp postEvent:[NSEvent keyEventWithType:NSEventTypeKeyUp location:NSZeroPoint modifierFlags:f timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:win.windowNumber context:nil characters:c charactersIgnoringModifiers:plain isARepeat:NO keyCode:code] atStart:NO];
}
// The last frame that the program drew. macOS refreshes a covered window too seldom for a picture of the screen.
static id<CAMetalDrawable> drawn;
static void shot(NSString *path) {
    id<MTLTexture> x = drawn.texture; if (!x) { fprintf(stderr, "no picture\n"); return; }
    NSUInteger w = x.width, h = x.height, row = w * 4;
    id<MTLBuffer> b = [x.device newBufferWithLength:row * h options:MTLResourceStorageModeShared];
    id<MTLCommandBuffer> c = [[x.device newCommandQueue] commandBuffer]; id<MTLBlitCommandEncoder> e = [c blitCommandEncoder];
    [e copyFromTexture:x sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0, 0, 0) sourceSize:MTLSizeMake(w, h, 1) toBuffer:b destinationOffset:0 destinationBytesPerRow:row destinationBytesPerImage:row * h];
    [e endEncoding]; [c commit]; [c waitUntilCompleted];
    uint8_t *p = b.contents; for (NSUInteger i = 0; i < row * h; i += 4) { uint8_t t = p[i]; p[i] = p[i + 2]; p[i + 2] = t; p[i + 3] = 255; }
    NSBitmapImageRep *r = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:&p pixelsWide:w pixelsHigh:h bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:row bitsPerPixel:32];
    [[r representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:path atomically:YES];
}
static NSEventModifierFlags flags(NSString *s) {
    NSEventModifierFlags f = 0;
    if ([s containsString:@"c"]) f |= NSEventModifierFlagCommand;
    if ([s containsString:@"s"]) f |= NSEventModifierFlagShift;
    if ([s containsString:@"o"]) f |= NSEventModifierFlagOption;
    if ([s containsString:@"t"]) f |= NSEventModifierFlagControl;
    return f;
}
static void step(void) {
    if (at >= steps.count) return;
    NSString *l = steps[at++]; NSArray<NSString *> *p = [l componentsSeparatedByString:@" "]; NSString *k = p[0]; double wait = 12;
    double a = p.count > 1 ? p[1].doubleValue : 0, b = p.count > 2 ? p[2].doubleValue : 0;
    if ([k isEqual:@"wait"]) wait = a;
    else if ([k isEqual:@"type"]) { NSString *t = [l substringFromIndex:5];
        // The system side keeps 16 letters at most while the program is busy, so a long text goes in parts.
        if (t.length > 8) { NSUInteger cut = [t rangeOfComposedCharacterSequenceAtIndex:8].location; steps[--at] = [@"type " stringByAppendingString:[t substringFromIndex:cut]]; t = [t substringToIndex:cut]; wait = 25; }
         [t enumerateSubstringsInRange:NSMakeRange(0, t.length) options:NSStringEnumerationByComposedCharacterSequences usingBlock:^(NSString *c, NSRange r, NSRange e, BOOL *stop) { press(key_of(c), 0, c, c); }]; }
    else if ([k isEqual:@"key"]) { // key 0 <flags or -> <character or name>
        NSDictionary *names = @{@"up": @(NSUpArrowFunctionKey), @"down": @(NSDownArrowFunctionKey), @"left": @(NSLeftArrowFunctionKey), @"right": @(NSRightArrowFunctionKey), @"f1": @(NSF1FunctionKey), @"enter": @13, @"tab": @9, @"esc": @27, @"back": @127, @"del": @(NSDeleteFunctionKey)};
        NSString *c = names[p[3]] ? [NSString stringWithFormat:@"%C", (unichar)[names[p[3]] unsignedShortValue]] : p[3];
        NSDictionary *codes = @{@"up": @126, @"down": @125, @"left": @123, @"right": @124, @"f1": @122, @"enter": @36, @"tab": @48, @"esc": @53, @"back": @51, @"del": @117};
        press(codes[p[3]] ? [codes[p[3]] unsignedShortValue] : key_of(c), flags(p[2]), [p[2] containsString:@"s"] ? c.uppercaseString : c, c);
    }
    else if ([k isEqual:@"down"]) mouse(NSEventTypeLeftMouseDown, a, b, p.count > 3 ? p[3].intValue : 1, p.count > 4 ? flags(p[4]) : 0);
    // clicks <x> <y> <how many>: all in one step. The window counts by the time at which a click
    // reaches it, so on a slow computer clicks that wait for their turn would be single ones.
    else if ([k isEqual:@"clicks"]) { last = spot(a, b);
        for (int n = 1; n <= p[3].intValue; n++) for (int up = 0; up < 2; up++)
            [NSApp sendEvent:[NSEvent mouseEventWithType:up ? NSEventTypeLeftMouseUp : NSEventTypeLeftMouseDown location:last modifierFlags:0 timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:win.windowNumber context:nil eventNumber:0 clickCount:n pressure:1]]; }
    else if ([k isEqual:@"drag"]) mouse(NSEventTypeLeftMouseDragged, a, b, 1, 0);
    else if ([k isEqual:@"move"]) mouse(NSEventTypeMouseMoved, a, b, 0, 0);
    else if ([k isEqual:@"up"]) mouse(NSEventTypeLeftMouseUp, a, b, 1, 0);
    else if ([k isEqual:@"wheel"]) {
        CGEventRef e = CGEventCreateScrollWheelEvent(NULL, kCGScrollEventUnitPixel, 2, (int32_t)-b, (int32_t)-a);
        NSPoint s = [win convertPointToScreen:spot(300, 300)];
        CGEventSetLocation(e, CGPointMake(s.x, NSScreen.screens[0].frame.size.height - s.y)); last = spot(300, 300);
        [NSApp postEvent:[NSEvent eventWithCGEvent:e] atStart:NO]; CFRelease(e);
    }
    else if ([k isEqual:@"size"]) { NSRect f = win.frame; f.size = NSMakeSize(a, b); [win setFrame:f display:YES]; wait = 150; }
    else if ([k isEqual:@"title"]) printf("title %s\n", win.title.UTF8String);
    else if ([k isEqual:@"active"]) printf("active %d front %d\n", NSApp.active, [NSWorkspace.sharedWorkspace.frontmostApplication.bundleIdentifier ?: @"" length] > 0);
    else if ([k isEqual:@"mark"]) printf("mark %s %.2f\n", p[1].UTF8String, ms() - began);
    else if ([k isEqual:@"shot"]) shot([l substringFromIndex:5]);
    // put <file> <text>: another program writes the file while the window is open.
    else if ([k isEqual:@"put"]) [[[l substringFromIndex:5 + p[1].length] stringByAppendingString:@"\n"] writeToFile:p[1] atomically:NO encoding:NSUTF8StringEncoding error:nil];
    // logo <file>: the picture that the Dock shows for the program.
    else if ([k isEqual:@"logo"]) {
        NSBitmapImageRep *to = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:128 pixelsHigh:128 bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
        NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:to];
        [NSApp.applicationIconImage drawInRect:NSMakeRect(0, 0, 128, 128)];
        [[to representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:p[1] atomically:YES];
    }
    else if ([k isEqual:@"close"]) [win performClose:nil];
    else if ([k isEqual:@"quit"]) [NSApp terminate:nil];
    fflush(stdout);
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(wait * NSEC_PER_MSEC)), dispatch_get_main_queue(), ^{ step(); });
}
__attribute__((constructor)) static void hands(void) {
    const char *f = getenv("EDIT_HANDS"); if (!f) return;
    // `edit` only starts the window. The hands belong to the program that has one.
    if (strcmp(getprogname(), "edit-window")) return;
    // A window that the program starts itself plays its own steps, never the same ones again.
    if ([NSProcessInfo.processInfo.arguments containsObject:@"--inside"]) { f = getenv("EDIT_HANDS_INSIDE"); if (!f) f = "/dev/null"; }
    NSPasteboard *own = [NSPasteboard pasteboardWithUniqueName];
    if (getenv("EDIT_CLIP")) { [own clearContents]; [own setString:@(getenv("EDIT_CLIP")) forType:NSPasteboardTypeString]; }
    Class meta = object_getClass(NSPasteboard.class);
    Method gp = class_getClassMethod(NSPasteboard.class, @selector(generalPasteboard));
    class_replaceMethod(meta, @selector(generalPasteboard), imp_implementationWithBlock(^NSPasteboard *(id s) { return own; }), method_getTypeEncoding(gp));
    began = ms();
    steps = [[NSString stringWithContentsOfFile:@(f) encoding:NSUTF8StringEncoding error:nil] ?: @"" componentsSeparatedByString:@"\n"].mutableCopy;
    Class app = NSApplication.class, w = NSWindow.class;
    Class l = CAMetalLayer.class; BOOL told = getenv("EDIT_FRAMES") != NULL;
    IMP next = method_getImplementation(class_getInstanceMethod(l, @selector(nextDrawable)));
    IMP only = method_getImplementation(class_getInstanceMethod(l, @selector(setFramebufferOnly:)));
    swap(l, @selector(setFramebufferOnly:), ^(id s, BOOL x) { ((void (*)(id, SEL, BOOL))only)(s, @selector(setFramebufferOnly:), NO); });
    swap(l, @selector(nextDrawable), ^id(CAMetalLayer *s) {
        s.framebufferOnly = NO;
        id d = ((id(*)(id, SEL))next)(s, @selector(nextDrawable)); drawn = d;
        if (told) { printf("frame %.1f\n", ms() - began); fflush(stdout); }
        return d; });
    // A made scroll event knows no window: it is told this one.
    IMP whose = method_getImplementation(class_getInstanceMethod(NSEvent.class, @selector(window)));
    IMP where = method_getImplementation(class_getInstanceMethod(NSEvent.class, @selector(locationInWindow)));
    swap(NSEvent.class, @selector(window), ^id(NSEvent *s) { return s.type == NSEventTypeScrollWheel ? win : ((id(*)(id, SEL))whose)(s, @selector(window)); });
    IMP number = method_getImplementation(class_getInstanceMethod(NSEvent.class, @selector(windowNumber)));
    swap(NSEvent.class, @selector(windowNumber), ^NSInteger(NSEvent *s) { return s.type == NSEventTypeScrollWheel ? win.windowNumber : ((NSInteger(*)(id, SEL))number)(s, @selector(windowNumber)); });
    swap(NSEvent.class, @selector(locationInWindow), ^NSPoint(NSEvent *s) { return s.type == NSEventTypeScrollWheel ? last : ((NSPoint(*)(id, SEL))where)(s, @selector(locationInWindow)); });
    swap(app, @selector(activateIgnoringOtherApps:), ^(id s, BOOL x) {});
    IMP policy = method_getImplementation(class_getInstanceMethod(app, @selector(setActivationPolicy:)));
    swap(app, @selector(setActivationPolicy:), ^BOOL(id s, NSInteger x) { return ((BOOL(*)(id, SEL, NSInteger))policy)(s, @selector(setActivationPolicy:), NSApplicationActivationPolicyAccessory); });
    swap(app, @selector(keyWindow), ^NSWindow *(id s) { return win; });
    swap(app, @selector(mainWindow), ^NSWindow *(id s) { return win; });
    swap(w, @selector(occlusionState), ^NSWindowOcclusionState(id s) { return NSWindowOcclusionStateVisible; });
    swap(w, @selector(isKeyWindow), ^BOOL(id s) { return s == win; });
    swap(w, @selector(makeKeyWindow), ^(id s) {});
    id show = ^(NSWindow *s, id x) {
        if (win) return;
        // With a locked screen the opening animation stops at 98% of the size, and macOS scales each click with it.
        win = s; s.animationBehavior = NSWindowAnimationBehaviorNone; [s orderBack:nil];
        printf("window %.1f\n", ms() - began); fflush(stdout);
        [NSNotificationCenter.defaultCenter postNotificationName:NSWindowDidBecomeKeyNotification object:s];
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 250 * NSEC_PER_MSEC), dispatch_get_main_queue(), ^{ step(); });
    };
    swap(w, @selector(makeKeyAndOrderFront:), show);
    swap(w, @selector(orderFrontRegardless), ^(NSWindow *s) { ((void (^)(NSWindow *, id))show)(s, nil); });
}
