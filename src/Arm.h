// The brain of the robot arm. It knows nothing about pins or motors, so the same
// code runs on the ESP32, in the simulator and in the tests.
#pragma once
#include <stdint.h>

enum Joint { TURN, SHOULDER, ELBOW, WRIST, TWIST, CLAW, JOINTS };

// All angles are in degrees.
//   TURN      0 = forward, + = left
//   SHOULDER  0 = straight up, + = leaning forward
//   ELBOW     0 = straight, + = bending down
//   WRIST     0 = straight, + = up
//   TWIST     0 = flat, + = to the right
//   CLAW      0 = closed, 90 = open
struct Pose { float a[JOINTS]; };

struct Light { uint8_t r, g, b; };

struct Buttons { bool move, rec, play, stop; };

enum class State { Asleep, Setup, Live, Recording, Playing };

extern const Pose HOME;        // both arms look like this in the pictures of the README
extern const float LOWEST[JOINTS], HIGHEST[JOINTS];   // how far each joint may go
extern const float SPEED[JOINTS], ACCEL[JOINTS];      // degrees per second, and per second per second

// Sizes in mm, the same as in hardware/arm.py
constexpr float SHOULDER_HEIGHT = 110.5f, UPPER = 130, FORE = 105, HAND = 146.3f;

struct Point { float out, up; };                      // from the middle of the base, and from the desk
Point wristAt(const Pose& p);
Point clawAt(const Pose& p);
bool hitsSomething(const Pose& p);                    // the desk, or the arm's own base
Pose makeSafe(Pose p);                                // the nearest pose that doesn't

// A button that has to stay the same for 30 ms before it counts.
class Press {
 public:
  bool down = false, clicked = false, released = false;
  float held = 0;
  void update(bool raw, float dt);
 private:
  float t = 0;
};

class Arm {
 public:
  static const int FRAMES_PER_SECOND = 25, MAX_FRAMES = 60 * FRAMES_PER_SECOND;

  bool calibrated = false;              // the arm only wakes up when the small arm has been calibrated

  // Call this about 50 times a second.
  void update(const Pose& small, const Buttons& b, float dt);

  State state() const { return st; }
  bool motorsOn() const { return st != State::Asleep; }
  bool moving() const { return st == State::Live && move.down; }
  const Pose& pose() const { return pos; }
  Light light() const;

  // Each of these is true once, when main.cpp has something to do.
  bool wantsCalibration() { return take(calibrate); }
  bool wantsSave() { return take(save); }

  int frames = 0;                       // the recording
  int16_t tape[MAX_FRAMES][JOINTS];     // in 1/50 degree

 private:
  State st = State::Asleep;
  Pose pos = HOME, target = HOME, hand = HOME;
  float vel[JOINTS] = {};
  Press move, rec, play;
  bool calibrate = false, save = false, longPress = false, arrived = false, fresh = true;
  float clock = 0, tapeTime = 0, rest = 0;

  static bool take(bool& f) { bool was = f; f = false; return was; }
  void go(State s);
  void follow(const Pose& to, float dt);
  void brake();
  void record(float dt);
  void replay(float dt);
};
