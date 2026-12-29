// Ask macOS to sleep the built-in display on lid closure. Leave system sleep alone.
#include <CoreGraphics/CoreGraphics.h>
#include <IOKit/IOKitLib.h>
#include <IOKit/ps/IOPowerSources.h>
#include <IOKit/ps/IOPSKeys.h>
#include <IOKit/pwr_mgt/IOPM.h>
#include <dispatch/dispatch.h>
#include <os/log.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static bool on_ac(void) {
    CFTypeRef info = IOPSCopyPowerSourcesInfo();
    if (!info) return false;
    CFStringRef source = IOPSGetProvidingPowerSourceType(info);
    bool ac = source && CFEqual(source, CFSTR(kIOPSACPowerValue));
    CFRelease(info);
    return ac;
}

static int lid_closed(io_service_t root) {
    CFTypeRef state = IORegistryEntryCreateCFProperty(root, CFSTR(kAppleClamshellStateKey), NULL, 0);
    if (!state) return -1;
    int closed = CFEqual(state, kCFBooleanTrue);
    CFRelease(state);
    return closed;
}

// displaysleepnow affects every display. Skip docked, mirrored and virtual displays.
enum panel { OTHER, ASLEEP, AWAKE };
static enum panel display(void) {
    CGDirectDisplayID ids[2];
    uint32_t count;
    if (CGGetOnlineDisplayList(2, ids, &count) != kCGErrorSuccess || count != 1 ||
        !CGDisplayIsBuiltin(ids[0])) return OTHER;
    return CGDisplayIsAsleep(ids[0]) ? ASLEEP : AWAKE;
}

static bool active_user(void) {
    struct stat console;
    return stat("/dev/console", &console) == 0 && console.st_uid == getuid();
}

static int closed;
static unsigned generation;

static void changed(void *context, io_service_t root, natural_t message, void *argument) {
    (void)context;
    (void)argument;
    if (message != kIOPMMessageClamshellStateChange) return;
    int next = lid_closed(root);
    if (next < 0 || next == closed) return;
    closed = next;
    unsigned event = ++generation;
    if (!closed || !on_ac()) return;

    // Let the lock and any display reconfiguration finish. Ignore an intervening reopen.
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 2 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{
        if (event != generation || !active_user() || !on_ac() || lid_closed(root) != 1) return;
        enum panel state = display();
        if (state == OTHER) return;
        if (state == AWAKE && system("/usr/bin/pmset displaysleepnow") != 0)
            os_log_error(OS_LOG_DEFAULT, "Display sleep request failed");

        // Verify once so a short lid test can be checked after reopening.
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 5 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{
            if (event != generation || !on_ac() || lid_closed(root) != 1) return;
            switch (display()) {
                case ASLEEP: os_log(OS_LOG_DEFAULT, "Lid closed: built-in display asleep"); break;
                case AWAKE: os_log_error(OS_LOG_DEFAULT, "Lid closed: built-in display still awake"); break;
                case OTHER: break;
            }
        });
    });
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "--status") == 0) {
        switch (display()) {
            case AWAKE: puts("Built-in display: awake"); break;
            case ASLEEP: puts("Built-in display: asleep"); break;
            case OTHER: puts("Display sleep skipped: no single built-in display detected"); break;
        }
        return 0;
    }
    if (argc != 1) return 2;

    io_service_t root = IOServiceGetMatchingService(kIOMainPortDefault, IOServiceMatching("IOPMrootDomain"));
    if (!root || (closed = lid_closed(root)) < 0) return 1;
    IONotificationPortRef port = IONotificationPortCreate(kIOMainPortDefault);
    io_object_t subscription;
    if (!port || IOServiceAddInterestNotification(port, root, kIOGeneralInterest,
            changed, NULL, &subscription) != KERN_SUCCESS) return 1;
    IONotificationPortSetDispatchQueue(port, dispatch_get_main_queue());
    dispatch_main();
}
