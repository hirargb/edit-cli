// The logo of edit, and its place in the Dock. A program without a bundle has no picture of its own
// there, so macOS shows its picture for a command. This draws ours when the window starts.
//
//     tools/logo.sh   makes the pictures of the README from this drawing
#import <AppKit/AppKit.h>

static NSColor *ink(unsigned rgb, double a) {
    return [NSColor colorWithSRGBRed:(rgb >> 16) / 255.0 green:(rgb >> 8 & 255) / 255.0 blue:(rgb & 255) / 255.0 alpha:a];
}

// On a field of 1024 points, with y upwards. The body takes 824 of them, as Apple's icons do.
static void draw_logo(void) {
    NSBezierPath *body = [NSBezierPath bezierPathWithRoundedRect:NSMakeRect(100, 100, 824, 824) xRadius:186 yRadius:186];
    [[[NSGradient alloc] initWithStartingColor:ink(0x15171C, 1) endingColor:ink(0x2B2F38, 1)] drawInBezierPath:body angle:90];
    NSBezierPath *edge = [NSBezierPath bezierPathWithRoundedRect:NSMakeRect(103, 103, 818, 818) xRadius:183 yRadius:183];
    edge.lineWidth = 6;
    [ink(0xFFFFFF, 0.12) setStroke];
    [edge stroke];

    // The letter: an open ring of 88 points, and the bar that closes its upper half.
    NSPoint middle = NSMakePoint(442, 512);
    NSBezierPath *e = [NSBezierPath bezierPath];
    [e moveToPoint:NSMakePoint(middle.x - 156, middle.y)];
    [e lineToPoint:NSMakePoint(middle.x + 156, middle.y)];
    [e appendBezierPathWithArcWithCenter:middle radius:156 startAngle:0 endAngle:318];
    e.lineWidth = 88;
    e.lineJoinStyle = NSLineJoinStyleMiter;
    [ink(0xF1F3F6, 1) setStroke];
    [e stroke];

    // The cursor of the editor, in its own blue.
    [ink(0x7FB2FF, 1) setFill];
    [[NSBezierPath bezierPathWithRoundedRect:NSMakeRect(714, 262, 68, 500) xRadius:20 yRadius:20] fill];
}

// 256 pixels are sharp in the largest Dock. An image that macOS draws itself would cost 110 ms at each start.
NSBitmapImageRep *edit_logo(void) {
    enum { SIDE = 256 };
    NSBitmapImageRep *to = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:SIDE pixelsHigh:SIDE
        bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
    to = [to bitmapImageRepByRetaggingWithColorSpace:NSColorSpace.sRGBColorSpace];
    [NSGraphicsContext saveGraphicsState];
    NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:to];
    NSAffineTransform *fit = [NSAffineTransform transform];
    [fit scaleBy:SIDE / 1024.0];
    [fit concat];
    draw_logo();
    [NSGraphicsContext restoreGraphicsState];
    return to;
}

void edit_show_logo(void) {
    @autoreleasepool {
        NSImage *logo = [[NSImage alloc] initWithSize:NSMakeSize(128, 128)];
        [logo addRepresentation:edit_logo()];
        NSApp.applicationIconImage = logo;
    }
}
