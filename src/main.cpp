// Robot Arm: reads the small arm and moves the big one.
#include <Arduino.h>
#include <LittleFS.h>
#include <Preferences.h>
#include <Wire.h>
#include "Arm.h"
#include "config.h"

static Arm& arm = *new Arm();
static Preferences settings;
static float zero[JOINTS];                     // what the potentiometers say in the home pose

// ---------------- motor board (PCA9685) ----------------
static const uint8_t BOARD = 0x40;
static bool boardOk = false;

static bool boardWrite(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(BOARD);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

static void motor(int slot, int us) {          // us = 0 switches the motor off
  int ticks = us ? (int)lroundf(us * 4096 / 20000.0f) : 4096;
  Wire.beginTransmission(BOARD);
  Wire.write(0x06 + 4 * slot);
  Wire.write(0);
  Wire.write(0);
  Wire.write(ticks & 0xFF);
  Wire.write(ticks >> 8);
  if (Wire.endTransmission() != 0) boardOk = false;
}

static void motorsOff() {
  for (int i = 0; i < JOINTS; i++) motor(MOTOR_SLOT[i], 0);
}

static bool boardBegin() {
  if (!boardWrite(0x00, 0x10)) return false;   // sleep, so the speed can be set
  boardWrite(0xFE, 121);                       // 50 times a second
  boardWrite(0x01, 0x04);
  boardWrite(0x00, 0x20);                      // wake up, and count registers up by itself
  delay(1);
  boardOk = true;
  motorsOff();
  return boardOk;
}

static void moveMotors(const Pose& p) {
  for (int i = 0; i < JOINTS; i++) {
    float us = 1500 + (p.a[i] - MOTOR_MID[i]) * MOTOR_WAY[i] * MOTOR_US_PER_DEGREE;
    motor(MOTOR_SLOT[i], (int)constrain(us, 500.0f, 2500.0f));
  }
}

// ---------------- small arm ----------------
static float potDegrees(int i) {
  uint32_t mv = 0;
  for (int n = 0; n < 8; n++) mv += analogReadMilliVolts(POT_PIN[i]);
  return mv / 8.0f / 3300 * POT_TURN;
}

static Pose readSmallArm() {
  Pose p;
  for (int i = 0; i < JOINTS; i++) {
    float turned = (potDegrees(i) - zero[i]) * POT_WAY[i];
    if (i == CLAW) turned *= 90.0f / TRIGGER_TURN;
    p.a[i] = HOME.a[i] + turned;
  }
  return p;
}

static void calibrate() {                      // the small arm is in the home pose right now
  for (int i = 0; i < JOINTS; i++) zero[i] = potDegrees(i);
  settings.putBytes("zero", zero, sizeof zero);
  arm.calibrated = true;
  Serial.println("Calibrated.");
}

// ---------------- recording ----------------
static void saveTape() {
  File f = LittleFS.open("/tape", "w");
  if (!f) return;
  f.write((const uint8_t*)arm.tape, arm.frames * sizeof arm.tape[0]);
  f.close();
}

static void loadTape() {
  File f = LittleFS.open("/tape", "r");
  if (!f) return;
  int n = f.read((uint8_t*)arm.tape, sizeof arm.tape);
  arm.frames = n > 0 ? n / (int)sizeof arm.tape[0] : 0;
  f.close();
}

void setup() {
  Serial.begin(115200);
  for (int pin : {PIN_MOVE, PIN_REC, PIN_PLAY, PIN_STOP}) pinMode(pin, INPUT_PULLUP);
  const int led[3] = {PIN_LED_R, PIN_LED_G, PIN_LED_B};
  for (int i = 0; i < 3; i++) {
    ledcSetup(i, 5000, 8);
    ledcAttachPin(led[i], i);
  }
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  Wire.setTimeOut(10);
  settings.begin("arm");
  arm.calibrated = settings.getBytes("zero", zero, sizeof zero) == sizeof zero;
  if (LittleFS.begin(true)) loadTape();
  if (!boardBegin()) Serial.println("I can't find the motor board. Check SDA, SCL, VCC and GND.");
}

void loop() {
  static uint32_t last = millis(), talk = 0;
  uint32_t now = millis();
  if (now - last < 20) { delay(1); return; }   // 50 times a second
  float dt = min((now - last) / 1000.0f, 0.05f);
  last = now;

  if (!boardOk) boardBegin();                  // also after the red button was pressed
  Buttons b = {!digitalRead(PIN_MOVE), !digitalRead(PIN_REC), !digitalRead(PIN_PLAY), !digitalRead(PIN_STOP) || !boardOk};
  Pose small = readSmallArm();
  static bool wasOn = false;
  arm.update(small, b, dt);
  if (arm.motorsOn()) moveMotors(arm.pose());
  else if (wasOn) motorsOff();
  wasOn = arm.motorsOn();

  if (arm.wantsCalibration()) calibrate();
  if (arm.wantsSave()) {
    saveTape();
    last = millis();                           // saving takes a moment
  }
  Light l = arm.light();
  if (!boardOk) l = now / 100 % 2 ? Light{150, 0, 0} : Light{0, 0, 0};
  ledcWrite(0, l.r);
  ledcWrite(1, l.g);
  ledcWrite(2, l.b);

  if (now - talk > 500) {                      // open the serial monitor to see the angles
    talk = now;
    Serial.printf("small: turn %.0f  shoulder %.0f  elbow %.0f  wrist %.0f  twist %.0f  claw %.0f\n",
                  small.a[0], small.a[1], small.a[2], small.a[3], small.a[4], small.a[5]);
  }
}
