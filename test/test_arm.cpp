// Checks for the arm's brain. Run with: python tools/build_sim.py --test
#include "../src/Arm.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int failed = 0, count = 0;
static void check(bool ok, const char* what) {
  count++;
  printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
  if (!ok) failed++;
}

const float DT = 0.02f;
static float rnd(float lo, float hi) { return lo + (hi - lo) * (float)rand() / (float)RAND_MAX; }
static Pose anyPose(float extra = 0) {
  Pose p;
  for (int i = 0; i < JOINTS; i++) p.a[i] = rnd(LOWEST[i] - extra, HIGHEST[i] + extra);
  return p;
}
static float apart(const Pose& a, const Pose& b) {
  float d = 0;
  for (int i = 0; i < JOINTS; i++) d = fmaxf(d, fabsf(a.a[i] - b.a[i]));
  return d;
}

struct Bench {                       // an arm with someone holding the small one
  Arm& arm = *new Arm();
  Pose small = HOME;
  Buttons b = {};
  float worstStep = 0;               // fastest movement, compared with what's allowed
  bool hit = false, tooFar = false;
  ~Bench() { delete &arm; }
  void run(float seconds) {
    for (int n = (int)lroundf(seconds / DT); n > 0; n--) {
      Pose was = arm.pose();
      bool on = arm.motorsOn();
      arm.update(small, b, DT);
      if (!arm.motorsOn()) continue;
      if (on) for (int i = 0; i < JOINTS; i++) worstStep = fmaxf(worstStep, fabsf(arm.pose().a[i] - was.a[i]) / (SPEED[i] * DT));
      hit |= hitsSomething(arm.pose());
      for (int i = 0; i < JOINTS; i++) tooFar |= arm.pose().a[i] < LOWEST[i] - 0.01f || arm.pose().a[i] > HIGHEST[i] + 0.01f;
    }
  }
  void tap(bool Buttons::*which, float seconds = 0.1f) { b.*which = true; run(seconds); b.*which = false; run(0.1f); }
  void wake() { arm.calibrated = true; run(0.2f); tap(&Buttons::play); }
};

int main() {
  const Pose A = {{30, 40, 60, 10, -45, 20}}, B = {{-40, 10, 100, -20, 60, 90}};
  {
    Point w = wristAt(HOME), c = clawAt(HOME);
    check(fabsf(w.out - 105) < 0.1f && fabsf(w.up - 240.5f) < 0.1f, "wrist is in the right place");
    check(fabsf(c.out - 251.3f) < 0.1f && fabsf(c.up - 240.5f) < 0.1f, "claw is in the right place");
    check(!hitsSomething(HOME) && !hitsSomething(A) && !hitsSomething(B), "normal poses are allowed");
    Pose low = {{0, 100, 60, 0, 0, 0}};
    check(hitsSomething(low), "a claw in the desk is noticed");
    Pose fold = {{0, 60, 130, -90, 0, 0}};
    check(hitsSomething(fold), "a claw in its own base is noticed");
    bool ok = true;
    for (int i = 0; i < 100000; i++) {
      Pose p = makeSafe(anyPose(60));
      ok &= !hitsSomething(p);
      for (int j = 0; j < JOINTS; j++) ok &= p.a[j] >= LOWEST[j] && p.a[j] <= HIGHEST[j];
    }
    check(ok, "100,000 random poses: always made safe");
  }
  {
    Bench t;
    t.tap(&Buttons::play);
    check(!t.arm.motorsOn(), "doesn't wake up before it's calibrated");
    t.b.rec = true; t.run(2.5f);
    bool early = t.arm.wantsCalibration();
    t.run(1);
    check(!early && t.arm.wantsCalibration() && !t.arm.wantsCalibration(), "holding REC for 3 seconds asks for calibration once");
    t.b.rec = false;
    t.small = A;
    t.wake();
    check(t.arm.state() == State::Live && apart(t.arm.pose(), A) < 0.5f, "wakes up in the same pose as the small arm");
  }
  {
    Bench t;
    t.wake();
    t.small = B; t.run(3);
    check(apart(t.arm.pose(), HOME) < 0.01f, "doesn't move when you aren't pressing MOVE");
    t.b.move = true; t.run(4);
    check(apart(t.arm.pose(), B) < 0.1f, "copies the small arm while you press MOVE");
    check(t.worstStep <= 1.01f, "never faster than allowed");
    t.small = HOME; t.run(0.2f);
    t.b.move = false; t.run(0.6f);
    Pose p = t.arm.pose();
    t.run(2);
    check(apart(p, t.arm.pose()) < 0.1f, "stops when you let go, and stays there");
    check(apart(p, HOME) > 5 && apart(p, B) > 5, "lets go halfway");
  }
  {
    Bench t;
    t.wake();
    t.b.move = true;
    float over = 0;
    t.small.a[TURN] = 80;
    for (int i = 0; i < 200; i++) { t.run(DT); over = fmaxf(over, t.arm.pose().a[TURN] - 80); }
    check(over < 0.2f, "slows down in time and doesn't shoot past");
    float wobble = 0;
    for (int i = 0; i < 300; i++) { t.small.a[TURN] = 80 + rnd(-1, 1); t.run(DT); wobble = fmaxf(wobble, fabsf(t.arm.pose().a[TURN] - 80)); }
    check(wobble < 0.8f, "a shaky signal gets smoother");
  }
  {
    Bench t;
    t.wake();
    t.b.move = true; t.run(0.1f);
    t.b.rec = true; t.run(0.1f); t.b.rec = false;
    check(t.arm.state() == State::Recording, "REC starts a recording");
    t.small = A; t.run(2.5f);
    t.small = B; t.run(3);
    t.tap(&Buttons::rec);
    check(t.arm.state() == State::Live && t.arm.wantsSave() && !t.arm.wantsSave(), "REC again stops it and saves it once");
    check(abs(t.arm.frames - 141) < 6, "records 25 times a second");
    t.b.move = false; t.small = HOME; t.run(0.5f);
    t.tap(&Buttons::play);
    check(t.arm.state() == State::Playing, "PLAY repeats the recording");
    float nearA = 999, nearB = 999, nearHome = 999;
    int rounds = 0; bool atB = false;
    for (int i = 0; i < 2000; i++) {
      t.run(DT);
      nearA = fminf(nearA, apart(t.arm.pose(), A)); nearB = fminf(nearB, apart(t.arm.pose(), B)); nearHome = fminf(nearHome, apart(t.arm.pose(), HOME));
      bool now = apart(t.arm.pose(), B) < 3;
      if (now && !atB) rounds++;
      atB = now;
    }
    check(nearA < 2 && nearB < 2 && nearHome < 2, "it goes to the same places again");
    check(rounds >= 3, "again and again");
    check(t.worstStep <= 1.51f, "and never too fast");
    t.b.move = true; t.run(0.1f);
    check(t.arm.state() == State::Live, "pressing MOVE takes over from the recording");
  }
  {
    Bench t;
    t.wake();
    t.tap(&Buttons::play);
    check(t.arm.state() == State::Live, "PLAY does nothing without a recording");
    t.b.move = true; t.tap(&Buttons::rec);
    for (int i = 0; i < 65; i++) { t.small = makeSafe(anyPose()); t.run(1); }
    check(t.arm.state() == State::Live && t.arm.frames == Arm::MAX_FRAMES, "a recording stops by itself after a minute");
  }
  {
    Bench t;
    t.wake();
    t.b.move = true; t.small = B; t.run(0.3f);
    t.b.stop = true; t.run(DT);
    check(!t.arm.motorsOn(), "STOP works at once");
    t.b.play = true; t.run(1); t.b.stop = false; t.run(0.2f); t.b.play = false; t.run(1);
    check(!t.arm.motorsOn(), "and the arm doesn't wake up by itself");
    t.b.move = false;
    t.tap(&Buttons::play);
    check(t.arm.motorsOn(), "a new press on PLAY wakes it up");
  }
  {
    Bench t;
    t.small = A;
    t.b.play = true; t.run(3.5f);
    check(t.arm.state() == State::Setup && apart(t.arm.pose(), HOME) < 0.01f, "holding PLAY for 3 seconds: motors go to the home pose");
    t.b.play = false; t.run(1);
    check(t.arm.state() == State::Setup, "and they stay there");
    t.tap(&Buttons::play);
    t.run(1);
    check(t.arm.state() == State::Asleep, "until you press PLAY again");
  }
  {
    Bench t;
    t.wake();
    for (int i = 0; i < 30000; i++) {                  // ten minutes of wild use
      if (rand() % 40 == 0) t.small = anyPose(30);
      if (rand() % 100 == 0) t.b.move = rand() % 4 != 0;
      t.b.rec = rand() % 400 < 3 ? !t.b.rec : t.b.rec && rand() % 10;
      t.b.play = rand() % 600 < 3 ? !t.b.play : t.b.play && rand() % 10;
      t.run(DT);
    }
    check(t.arm.motorsOn(), "ten minutes of wild use: still awake");
    check(!t.hit, "it never touches the desk or its base");
    check(!t.tooFar, "no joint goes too far");
    check(t.worstStep <= 1.51f, "no sudden jumps");
  }
  printf("%d checks, %s\n", count, failed ? "SOME FAILED" : "all passed");
  return failed != 0;
}
