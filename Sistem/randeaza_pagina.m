#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#include <math.h>
#include <string.h>

// În scanurile de carte marginea cadrului și cotorul pot fi deplasate unul față de celălalt.
static CGRect zona_fara_vecina(CGContextRef context, BOOL dreapta) {
    size_t w = CGBitmapContextGetWidth(context), h = CGBitmapContextGetHeight(context);
    size_t pas = CGBitmapContextGetBytesPerRow(context);
    const unsigned char *pixeli = CGBitmapContextGetData(context);
    size_t y0 = h / 5, y1 = h * 4 / 5;
    size_t x0 = dreapta ? w / 10 : w * 6 / 10;
    size_t x1 = dreapta ? w * 4 / 10 : w * 9 / 10;
    size_t cotor = 0, maxim = (y1 - y0) / 2;
    for (size_t x = x0; x < x1; ++x) {
        size_t randuri = 0;
        for (size_t y = y0; y < y1; ++y) {
            for (size_t px = x - 2; px <= x + 2; ++px) {
                const unsigned char *p = pixeli + y * pas + px * 4;
                if (p[0] + p[1] + p[2] < 480) {
                    ++randuri;
                    break;
                }
            }
        }
        if (randuri > maxim) {
            cotor = x;
            maxim = randuri;
        }
    }
    if (!cotor) return CGRectMake(0, 0, w, h);
    size_t margine = dreapta ? cotor - 4 : cotor + 4;
    return dreapta ? CGRectMake(margine, 0, w - margine, h) : CGRectMake(0, 0, margine, h);
}

// Argumente: PDF, pagina PDF (de la 1), png, pagina tipărită (0 = cadru întreg), [--cotor].
int main(int argc, const char *argv[]) {
    @autoreleasepool {
        if (argc != 5 && (argc != 6 || strcmp(argv[5], "--cotor") != 0)) return 2;
        NSURL *pdf = [NSURL fileURLWithPath:@(argv[1])];
        NSInteger numar = [@(argv[2]) integerValue];
        NSInteger tipar = [@(argv[4]) integerValue];
        CGPDFDocumentRef document = CGPDFDocumentCreateWithURL((__bridge CFURLRef)pdf);
        if (!document) return 3;
        CGPDFPageRef pagina = numar > 0 ? CGPDFDocumentGetPage(document, numar) : NULL;
        if (!pagina) {
            CGPDFDocumentRelease(document);
            return 4;
        }

        CGRect cadru = CGPDFPageGetBoxRect(pagina, kCGPDFCropBox);
        if (CGPDFPageGetRotationAngle(pagina) % 180) {
            cadru.size = CGSizeMake(cadru.size.height, cadru.size.width);
        }
        if (CGRectIsEmpty(cadru)) {
            CGPDFDocumentRelease(document);
            return 5;
        }
        size_t inaltime = 1200;
        size_t latimeCadru = lround(inaltime * cadru.size.width / cadru.size.height);
        BOOL deschidere = tipar && latimeCadru > inaltime;
        size_t latime = deschidere ? latimeCadru / 2 : latimeCadru;
        CGFloat x = deschidere && tipar % 2 ? -(CGFloat)(latimeCadru - latime) : 0;

        CGColorSpaceRef rgb = CGColorSpaceCreateDeviceRGB();
        CGContextRef context = CGBitmapContextCreate(NULL, latime, inaltime, 8, 0, rgb,
                                                     (CGBitmapInfo)kCGImageAlphaNoneSkipLast);
        CGColorSpaceRelease(rgb);
        if (!context) {
            CGPDFDocumentRelease(document);
            return 5;
        }
        CGContextSetRGBFillColor(context, 1, 1, 1, 1);
        CGContextFillRect(context, CGRectMake(0, 0, latime, inaltime));
        CGRect tinta = CGRectMake(x, 0, latimeCadru, inaltime);
        CGContextConcatCTM(context, CGPDFPageGetDrawingTransform(pagina, kCGPDFCropBox, tinta, 0, true));
        CGContextDrawPDFPage(context, pagina);

        CGImageRef imagine = CGBitmapContextCreateImage(context);
        if (imagine && tipar && argc == 6) {
            CGImageRef decupata = CGImageCreateWithImageInRect(imagine, zona_fara_vecina(context, tipar % 2));
            if (decupata) {
                CGImageRelease(imagine);
                imagine = decupata;
            }
        }
        NSURL *png = [NSURL fileURLWithPath:@(argv[3])];
        CGImageDestinationRef output = CGImageDestinationCreateWithURL((__bridge CFURLRef)png,
                                                                       CFSTR("public.png"), 1, NULL);
        BOOL salvat = NO;
        if (output && imagine) {
            CGImageDestinationAddImage(output, imagine, NULL);
            salvat = CGImageDestinationFinalize(output);
        }
        if (output) CFRelease(output);
        if (imagine) CGImageRelease(imagine);
        CGContextRelease(context);
        CGPDFDocumentRelease(document);
        return salvat ? 0 : 6;
    }
}
