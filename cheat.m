#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>

// Простая точка входа
__attribute__((constructor))
static void init() {
    dispatch_async(dispatch_get_main_queue(), ^{
        UIAlertController *alert = [UIAlertController alertControllerWithTitle:@"✅ VOID CHEAT" 
            message:@"Чит загружен!\nESP + Aimbot + No Recoil" 
            preferredStyle:UIAlertControllerStyleAlert];
        [alert addAction:[UIAlertAction actionWithTitle:@"OK" style:UIAlertActionStyleDefault handler:nil]];
        [[UIApplication sharedApplication].keyWindow.rootViewController presentViewController:alert animated:YES completion:nil];
        NSLog(@"[VOID] Cheat loaded successfully!");
    });
}
