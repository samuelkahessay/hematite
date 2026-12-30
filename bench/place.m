// Puts another app's windows at a fixed place, for apps that always open on the main screen.
//
//   clang -dynamiclib -fobjc-arc -framework AppKit place.m -o place.dylib
//   DYLD_INSERT_LIBRARIES=place.dylib  PLACE="x y w h"  PLACE_LOG=file  [PLACE_DRY=1]
//
// x y is the window's lower left corner as macOS counts it, up from the main screen's lower left. The
// app also can't make itself the active one. With PLACE_DRY no window is ever shown.
#import <AppKit/AppKit.h>
#import <objc/runtime.h>

static NSRect place; static BOOL dry; static FILE *out;
#define NOTE(...) do { fprintf(out, __VA_ARGS__); fflush(out); } while (0)

static void swap(Class c, SEL s, IMP with, IMP *was) {
  Method m = class_getInstanceMethod(c, s);
  if (!m) { NOTE("no %s\n", sel_getName(s)); return; }
  *was = method_setImplementation(m, with);
}
static void (*setFrame)(id, SEL, NSRect, BOOL), (*setOrigin)(id, SEL, NSPoint), (*setTop)(id, SEL, NSPoint), (*centre)(id, SEL);
static void (*order)(id, SEL, NSInteger, NSInteger), (*front)(id, SEL, id), (*keyFront)(id, SEL, id), (*regardless)(id, SEL);

static void put(NSWindow *w) {
  NSRect f = place;
  if (!(w.styleMask & NSWindowStyleMaskTitled)) f.size = w.frame.size;  // a small panel keeps its size
  if (!NSEqualRects(w.frame, f)) setFrame(w, @selector(setFrame:display:), f, NO);
}
static void mySetFrame(NSWindow *w, SEL s, NSRect f, BOOL d) { f.origin = place.origin; setFrame(w, s, f, d); }
static void mySetOrigin(NSWindow *w, SEL s, NSPoint p) { setOrigin(w, s, place.origin); }
static void mySetTop(NSWindow *w, SEL s, NSPoint p) { setTop(w, s, NSMakePoint(place.origin.x, NSMaxY(place))); }
static void myCentre(NSWindow *w, SEL s) { put(w); }
static BOOL show(NSWindow *w, const char *how) {
  put(w); NSRect f = w.frame;
  NOTE("%s %s %.0f %.0f %.0f %.0f%s\n", how, object_getClassName(w), f.origin.x, f.origin.y, f.size.width, f.size.height, dry ? " (not shown)" : "");
  return !dry;
}
static void myOrder(NSWindow *w, SEL s, NSInteger m, NSInteger r) { if (m == NSWindowOut || show(w, "order")) order(w, s, m, r); }
static void myFront(NSWindow *w, SEL s, id a) { if (show(w, "front")) front(w, s, a); }
static void myKeyFront(NSWindow *w, SEL s, id a) { if (show(w, "key")) keyFront(w, s, a); }
static void myRegardless(NSWindow *w, SEL s) { if (show(w, "regardless")) regardless(w, s); }
static void noActivate(id a, SEL s, BOOL b) { NOTE("activation refused\n"); }

__attribute__((constructor)) static void begin(void) {
  const char *log = getenv("PLACE_LOG"), *at = getenv("PLACE");
  out = log ? fopen(log, "a") : stderr;
  double x, y, w, h;
  if (!at || sscanf(at, "%lf %lf %lf %lf", &x, &y, &w, &h) != 4) { fprintf(stderr, "PLACE is missing\n"); _exit(3); }
  place = NSMakeRect(x, y, w, h); dry = getenv("PLACE_DRY") != NULL;
  Class c = NSWindow.class; IMP none;
  swap(c, @selector(setFrame:display:), (IMP)mySetFrame, (IMP *)&setFrame);
  swap(c, @selector(setFrameOrigin:), (IMP)mySetOrigin, (IMP *)&setOrigin);
  swap(c, @selector(setFrameTopLeftPoint:), (IMP)mySetTop, (IMP *)&setTop);
  swap(c, @selector(center), (IMP)myCentre, (IMP *)&centre);
  swap(c, @selector(orderWindow:relativeTo:), (IMP)myOrder, (IMP *)&order);
  swap(c, @selector(orderFront:), (IMP)myFront, (IMP *)&front);
  swap(c, @selector(makeKeyAndOrderFront:), (IMP)myKeyFront, (IMP *)&keyFront);
  swap(c, @selector(orderFrontRegardless), (IMP)myRegardless, (IMP *)&regardless);
  swap(NSApplication.class, @selector(activateIgnoringOtherApps:), (IMP)noActivate, &none);
  swap(NSApplication.class, @selector(activate), (IMP)noActivate, &none);
  NOTE("loaded in %s%s\n", getprogname(), dry ? ", dry" : "");
}
