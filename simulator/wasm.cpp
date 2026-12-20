// Lets the browser run the arm's own code. Built by tools/build_sim.py.
#include "../src/Arm.h"
#define EXPORT(name) extern "C" __attribute__((export_name(#name)))

static Arm arm;
static Pose small = HOME;

EXPORT(begin) void begin() { arm.calibrated = true; }
EXPORT(small) float* smallArm() { return small.a; }
EXPORT(big) const float* bigArm() { return arm.pose().a; }
EXPORT(update) void update(int buttons, float dt) {
  arm.update(small, {(buttons & 1) != 0, (buttons & 2) != 0, (buttons & 4) != 0, (buttons & 8) != 0}, dt);
}
EXPORT(state) int state() { return (int)arm.state(); }
EXPORT(frames) int frames() { return arm.frames; }
EXPORT(light) int light() { Light l = arm.light(); return l.r << 16 | l.g << 8 | l.b; }
