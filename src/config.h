// Pins and settings. If a joint moves the wrong way, change its sign.
// (The elbow and wrist motors sit in the forearm, so they turn the other way.)
#pragma once

// Small arm: the potentiometers. Only these pins can measure while everything else works.
//                        turn shoulder elbow wrist twist trigger
const int POT_PIN[6]   = {36,  39,      34,   35,   32,   33};
const int POT_WAY[6]   = {-1,  -1,      1,    1,    -1,   -1};
const float POT_TURN   = 300;    // degrees a potentiometer can turn

// Big arm: the sockets on the motor board (PCA9685)
const int MOTOR_SLOT[6] = {0,  1,       2,    3,    4,    5};
const int MOTOR_WAY[6]  = {1,  1,       -1,   -1,   1,    -1};
const float MOTOR_MID[6] = {0, 35,      65,   0,    0,    22.5};  // the angle when a motor is in the middle
const float MOTOR_US_PER_DEGREE = 2000.0 / 180;                   // 500 to 2500 us is 180 degrees

#define TRIGGER_TURN 25          // degrees the trigger moves from open to squeezed

#define PIN_SDA 21
#define PIN_SCL 22
#define PIN_MOVE 25              // buttons, each one connects its pin to GND
#define PIN_REC 26
#define PIN_PLAY 27
#define PIN_STOP 14              // second contact of the big red button
#define PIN_LED_R 16
#define PIN_LED_G 17
#define PIN_LED_B 18
