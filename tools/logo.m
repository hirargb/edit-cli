// Writes the logo as a PNG:   logo <file>
#import <AppKit/AppKit.h>
NSBitmapImageRep *edit_logo(void);

int main(int n, char **words) {
    if (n != 2) return 2;
    return [[edit_logo() representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:@(words[1]) atomically:YES] ? 0 : 1;
}
