#include "Arm.h"
#include <math.h>

const Pose HOME = {{0, 0, 90, 0, 0, 45}};
const float LOWEST[JOINTS] = {-90, -30, 0, -90, -90, 0};
const float HIGHEST[JOINTS] = {90, 100, 130, 90, 90, 45};
const float SPEED[JOINTS] = {90, 60, 75, 120, 180, 180};
const float ACCEL[JOINTS] = {300, 200, 250, 500, 800, 1200};

static const float DEG = 3.14159265f / 180;
static float limit(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }

// ---------------- where is everything? ----------------
static Point along(Point p, float length, float angle) {   // angle: 0 = forward, 90 = up
  return {p.out + length * cosf(angle * DEG), p.up + length * sinf(angle * DEG)};
}
static float foreAngle(const Pose& p) { return 90 - p.a[SHOULDER] - p.a[ELBOW]; }
static Point elbowAt(const Pose& p) { return along({0, SHOULDER_HEIGHT}, UPPER, 90 - p.a[SHOULDER]); }
Point wristAt(const Pose& p) { return along(elbowAt(p), FORE, foreAngle(p)); }
Point clawAt(const Pose& p) { return along(wristAt(p), HAND, foreAngle(p) + p.a[WRIST]); }

// Is a ball of this size touching the desk, the turntable or the tower?
static bool ballHits(Point p, float r) {
  float out = fabsf(p.out);
  return p.up < r || (out < 43 + r && p.up < 66 + r) || (out < 33 + r && p.up < 129 + r);
}
bool hitsSomething(const Pose& p) {
  Point w = wristAt(p);
  float angle = foreAngle(p) + p.a[WRIST];
  // an open claw is wider, and it only reaches down when it's twisted
  float wide = 8 + (14 + 52 * sinf(p.a[CLAW] * DEG)) * fabsf(sinf(p.a[TWIST] * DEG));
  if (elbowAt(p).up < 27 || ballHits(w, 27) || ballHits(along(w, 70, angle), 27)) return true;
  Point tip = along(w, HAND, angle);
  return ballHits(tip, 10) || tip.up < wide * fabsf(cosf(angle * DEG)) + 4;
}

Pose makeSafe(Pose p) {
  for (int i = 0; i < JOINTS; i++) p.a[i] = limit(p.a[i], LOWEST[i], HIGHEST[i]);
  if (!hitsSomething(p)) return p;
  // Lift the arm in five different ways, a little more each time, until one works.
  static const int8_t WAYS[5][3] = {{-1, 0, 0}, {0, -1, 0}, {0, 0, 1}, {-1, -1, 0}, {-1, -1, 1}};
  for (float k = 0.25f; k < 180; k += k < 5 ? 0.25f : 2) {
    for (auto& way : WAYS) {
      Pose q = p;
      for (int j = 0; j < 3; j++) q.a[SHOULDER + j] = limit(p.a[SHOULDER + j] + k * way[j], LOWEST[SHOULDER + j], HIGHEST[SHOULDER + j]);
      if (!hitsSomething(q)) return q;
    }
  }
  return HOME;
}

// ---------------- buttons ----------------
void Press::update(bool raw, float dt) {
  clicked = released = false;
  if (raw == down) t = 0;
  else if ((t += dt) >= 0.03f) {
    down = raw;
    t = 0;
    (down ? clicked : released) = true;
    if (down) held = 0;
  }
  if (down) held += dt;
}

// ---------------- moving ----------------
void Arm::go(State s) {
  st = s;
  tapeTime = rest = 0;
  arrived = false;
}

// Where the arm ends up if it starts braking now.
void Arm::brake() {
  for (int i = 0; i < JOINTS; i++) target.a[i] = pos.a[i] + vel[i] * fabsf(vel[i]) / (2 * ACCEL[i]);
}

// Moves every joint towards its goal: speed up, keep going, slow down in time.
void Arm::follow(const Pose& to, float dt) {
  Pose next = pos;
  for (int i = 0; i < JOINTS; i++) {
    float d = to.a[i] - pos.a[i];
    float want = fminf(SPEED[i], sqrtf(1.6f * ACCEL[i] * fabsf(d)));
    if (want * dt > fabsf(d)) want = fabsf(d) / dt;
    if (d < 0) want = -want;
    vel[i] += limit(want - vel[i], -ACCEL[i] * dt, ACCEL[i] * dt);
    next.a[i] = limit(pos.a[i] + vel[i] * dt, LOWEST[i], HIGHEST[i]);
  }
  if (hitsSomething(next)) next = makeSafe(next);      // the way there must be safe too
  for (int i = 0; i < JOINTS; i++) {
    float most = SPEED[i] * 1.5f * dt;
    next.a[i] = pos.a[i] + limit(next.a[i] - pos.a[i], -most, most);
    vel[i] = (next.a[i] - pos.a[i]) / dt;
  }
  if (hitsSomething(next) && !hitsSomething(pos)) {    // no good way around it: wait
    for (int i = 0; i < JOINTS; i++) vel[i] = 0;
    return;
  }
  pos = next;
}

void Arm::record(float dt) {
  tapeTime += dt;
  while (tapeTime * FRAMES_PER_SECOND >= frames && frames < MAX_FRAMES) {
    for (int i = 0; i < JOINTS; i++) tape[frames][i] = (int16_t)lroundf(pos.a[i] * 50);
    frames++;
  }
}

void Arm::replay(float dt) {
  float f = arrived ? tapeTime * FRAMES_PER_SECOND : 0;
  int n = (int)f;
  if (n >= frames - 1) { n = frames - 1; f = n; }
  int m = n + 1 < frames ? n + 1 : n;
  for (int i = 0; i < JOINTS; i++) target.a[i] = (tape[n][i] + (tape[m][i] - tape[n][i]) * (f - n)) / 50;
  target = makeSafe(target);

  float far = 0;
  for (int i = 0; i < JOINTS; i++) far = fmaxf(far, fabsf(target.a[i] - pos.a[i]));
  if (!arrived) {                                      // go to the start first
    if (far < 1) { arrived = true; tapeTime = 0; }
  } else if (n == frames - 1) {                        // a short rest, then again
    if ((rest += dt) > 0.5f) { arrived = false; rest = 0; }
  } else if (far < 12) {
    tapeTime += dt;                                    // the tape waits if the arm can't keep up
  }
}

// ---------------- everything together ----------------
void Arm::update(const Pose& small, const Buttons& b, float dt) {
  clock += dt;
  // smooth the small arm a little, because potentiometers are noisy
  float k = fresh ? 1 : dt / (0.05f + dt);
  fresh = false;
  for (int i = 0; i < JOINTS; i++) hand.a[i] += (small.a[i] - hand.a[i]) * k;

  move.update(b.move, dt);
  rec.update(b.rec, dt);
  play.update(b.play, dt);
  if (b.stop) {                                        // the red button also cuts the motors' power
    go(State::Asleep);
    longPress = true;                                  // holding a button while you let go does nothing
    return;
  }
  if (!rec.down && !play.down && !rec.released && !play.released) longPress = false;

  switch (st) {
    case State::Asleep:
      if (rec.down && rec.held > 3 && !longPress) calibrate = longPress = true;
      if (play.down && play.held > 3 && !longPress) {
        longPress = true;
        pos = target = HOME;
        go(State::Setup);
      } else if (play.released && !longPress && calibrated) {
        pos = target = makeSafe(hand);
        for (float& v : vel) v = 0;
        go(State::Live);
      }
      return;

    case State::Setup:
      if (play.clicked) { longPress = true; go(State::Asleep); }
      return;

    case State::Playing:
      if (play.clicked || move.clicked) { go(State::Live); brake(); }
      else replay(dt);
      break;

    case State::Live:
    case State::Recording:
      if (move.down) target = makeSafe(hand);
      else if (move.released) brake();
      if (st == State::Recording) {
        record(dt);
        if (rec.clicked || play.clicked || frames == MAX_FRAMES) {
          save = true;
          go(play.clicked && frames > 1 ? State::Playing : State::Live);
        }
      } else if (rec.clicked) {
        frames = 0;
        go(State::Recording);
      } else if (play.clicked && frames > 1) {
        go(State::Playing);
      }
      break;
  }
  follow(target, dt);
}

Light Arm::light() const {
  bool blink = fmodf(clock, 0.6f) < 0.3f;
  uint8_t breathe = (uint8_t)(45 + 40 * sinf(clock * 2));
  switch (st) {
    case State::Asleep: return calibrated ? Light{0, 0, breathe} : blink ? Light{120, 60, 0} : Light{0, 0, 0};
    case State::Setup: return {120, 60, 0};
    case State::Recording: return blink ? Light{160, 0, 0} : Light{30, 0, 0};
    case State::Playing: return {90, 0, 110};
    default: return move.down ? Light{0, 120, 20} : Light{60, 60, 60};
  }
}
