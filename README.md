# Robot Arm

Two robot arms. You move the small one with your hand, and the big one clamped to your desk does the same thing. Squeeze the trigger and its three-finger claw grabs.

![Both arms](docs/images/render-both.png)

*The pictures are computer renders. I haven't built it yet. Real photos are coming once the parts arrive.*

## What it does

- **Copies you.** Every joint of the small arm has a sensor, and the big arm has a motor in the same place.
- **Repeats you.** Press REC, move the arm, and press REC again. PLAY repeats it again and again, up to a minute long, even after you switch it off.
- **Looks after itself.** It moves smoothly, never too fast, and it knows where your desk is, so it doesn't push the claw into it.
- **Stops.** The arm only copies you while your thumb is on the MOVE button. The big red button cuts the motors' power.

| | |
|---|---|
| Joints | 5, plus the claw |
| Claw | 3 fingers that close together, for things up to about 5 cm |
| Reach | 38 cm from the shoulder |
| Lifts | about 100 g, like a small ball or a marker |
| Fits desks | 5 to 40 mm thick |

![The claw, closed and open](docs/images/render-claw.png)

## How to use it

| Button | What it does |
|---|---|
| **PLAY** (green) | Wakes the arm up. After that: starts and stops the recording you made |
| **MOVE** (on the handle) | Hold it with your thumb, and the big arm copies you |
| **REC** (red) | Starts and stops a recording |
| **STOP** (big red one) | Motors off. Twist it to let it go, then press PLAY |

**Before you wake it up,** put the small arm in about the same shape as the big one. Otherwise the big one jumps to the small one's position.

| Light | What it means |
|---|---|
| Blue, slow | Asleep |
| White | Awake, holding still |
| Green | Copying you |
| Red, blinking | Recording |
| Purple | Repeating |
| Orange | Not calibrated yet (blinking), or setting up the motors |
| Red, very fast | It can't find the motor board |

## Try it without building it

Download this repo and open `simulator/index.html` (it needs internet for the 3D part). It runs the same code as the real arm. Click **Show me** and it picks up a ball.

## Parts

| # | Part | Needed | AED | USD | Link |
|---|------|--------|-----|-----|------|
| 1 | ESP32 board, WROOM-32, 30 pins, USB-C, pins soldered | 1 | 17.59 | $4.79 | [AliExpress](https://www.aliexpress.com/item/1005006863895185.html) |
| 2 | Strong motor for the shoulder: DS3225 servo, 25 kg, 180 degrees | 1 | 59.74 | $16.27 | [search](https://www.aliexpress.com/w/wholesale-DS3225-25kg-servo-180-degree.html) |
| 3 | Motors for turn, elbow and wrist: MG996R, 180 degrees, metal gears | 3 | 51.24 | $13.95 | [search](https://www.aliexpress.com/w/wholesale-MG996R-servo-180-degree.html) |
| 4 | Round metal servo horn, 25T, M3 holes | 4 (pack of 5) | 32.11 | $8.74 | [search](https://www.aliexpress.com/w/wholesale-25T-metal-servo-horn-round-disc.html) |
| 5 | Small motor: MG90S, metal gears, 180 degrees | 2 (pack of 4) | 38.52 | $10.49 | [search](https://www.aliexpress.com/w/wholesale-MG90S-servo-180-metal-gear.html) |
| 6 | Motor board PCA9685, 16 channels | 1 | 11.54 | $3.14 | [search](https://www.aliexpress.com/w/wholesale-PCA9685-16-channel-servo-driver.html) |
| 7 | Potentiometer WH148, 2K, linear, 3 legs | 6 (pack of 10) | 13.02 | $3.55 | [search](https://www.aliexpress.com/w/wholesale-WH148-linear-potentiometer-10pcs.html) |
| 8 | Emergency stop button, 22 mm, 1NO1NC, stays down | 1 | 33.67 | $9.17 | [search](https://www.aliexpress.com/w/wholesale-22mm-emergency-stop-button-1NO1NC.html) |
| 9 | Push button, 12 mm, springs back | 3 (pack of 6) | 12.22 | $3.33 | [search](https://www.aliexpress.com/w/wholesale-12mm-momentary-push-button-6-colors.html) |
| 10 | RGB light module KY-016, 4 pins | 1 | 3.10 | $0.84 | [AliExpress](https://www.aliexpress.com/item/32763494360.html) |
| 11 | Power supply 6 V 5 A, plug 5.5 x 2.5 mm | 1 | 45.15 | $12.29 | [search](https://www.aliexpress.com/w/wholesale-6V-5A-power-supply-adapter.html) |
| 12 | EU to UK plug adapter with a fuse | 1 | 11.71 | $3.19 | [search](https://www.aliexpress.com/w/wholesale-EU-to-UK-plug-adapter-fused.html) |
| 13 | Power socket 5.5 x 2.5 mm with screw terminals | 1 (pack of 5) | 16.26 | $4.43 | [search](https://www.aliexpress.com/w/wholesale-DC-female-jack-5.5x2.5-screw-terminal-adapter.html) |
| 14 | Servo extension cable, 100 cm, male to female | 6 (pack of 10) | 30.31 | $8.25 | [search](https://www.aliexpress.com/w/wholesale-servo-extension-cable-100cm.html) |
| 15 | Jumper wires, female to female, 20 cm | 9 (pack of 40) | 9.80 | $2.67 | [AliExpress](https://www.aliexpress.com/item/1005009533903770.html) |
| 16 | Thick wire, 20 AWG, red and black | 1 m (pack of 5 m) | 17.96 | $4.89 | [search](https://www.aliexpress.com/w/wholesale-20AWG-silicone-wire-red-black-2-pin.html) |
| 17 | USB-C cable that carries data | 1 | 16.80 | $4.57 | [search](https://www.aliexpress.com/w/wholesale-UGREEN-USB-A-to-type-C-cable.html) |
| 18 | M3 x 10 mm self-tapping screws, pan head | 1 pack of 50 | 9.99 | $2.72 | [AliExpress](https://www.aliexpress.com/item/1005006485223267.html) |
| 19 | M3 x 6 mm self-tapping screws | 6 (pack of 50) | 8.19 | $2.23 | [AliExpress](https://www.aliexpress.com/item/1005009385119995.html) |
| 20 | M3 x 8 mm machine screws | 16 (pack of 25) | 6.05 | $1.65 | [search](https://www.aliexpress.com/w/wholesale-M3x8-machine-screws.html) |
| 21 | M8 x 60 mm screw with a knob | 1 (pack of 3) | 15.38 | $4.19 | [search](https://www.aliexpress.com/w/wholesale-M8x60-star-knob-screw.html) |
| 22 | M8 hex nut, DIN 934 | 1 (pack of 20) | 14.83 | $4.04 | [search](https://www.aliexpress.com/w/wholesale-M8-hex-nut-DIN934.html) |
| 23 | 3D-printed parts (27 pieces) | 1 | 121.19* | $33.00* | [case files](https://github.com/Saigamer007pro/Robot-Arm/tree/main/hardware/stl) |
| 24 | Shipping | 1 | 0.00 | $0.00 |  |
| | **Total** | | **596.37** | **$162.39** | |

These are the prices in my AliExpress cart on 20 December 2026, and they change a lot. The price with a * is an estimate. *Search* links show you a list to pick from. Notes on which option to pick are in [BOM.csv](BOM.csv). You also need a soldering iron, hot glue, a few rubber bands and a screwdriver.

## Wiring

![Wiring](docs/images/wiring.svg)

You have to solder wires to the 6 potentiometers and the 3 buttons, and two wires (VCC and GND) to the free end of the motor board. Everything else plugs in or has screws. For the thin wires, cut up the 4 spare extension cables. The capacitor is only needed if your motor board doesn't have one. Leave enough slack at every joint, so the wires don't pull when the arm moves.

## Put the code on it

1. Install [VS Code](https://code.visualstudio.com/) and the [PlatformIO](https://platformio.org/install/ide?install=vscode) extension.
2. Open this folder, **press STOP down**, and connect the ESP32 with a USB cable that carries data.
3. Click the arrow at the bottom (Upload).
4. Take the USB cable out again. **Never use the arm with USB plugged in:** USB can power the motors too, even when STOP is pressed.

## Build it

![The big arm, pulled apart](docs/images/render-exploded.png)

**Measure first.** Sellers make motors in slightly different sizes, mostly the MG996R. If yours are different, change the numbers at the top of `hardware/arm.py` and run it again.

**Print** the files in `hardware/stl`. They're already the right way round. Print `big_pin` and `big_finger` 3 times and the others once. Skip `big_screw_knob` if your clamp screw already has a knob. For the `big_` files, use 4 walls and 40% infill. For the `small_` files, 2 walls and 15% are enough. Dark grey, orange and white look like the pictures.

### 1. Test on the table

Wire everything up without the arms. **Nothing may be attached to the motors yet.** Switch it on and hold **PLAY for 3 seconds**. The light turns orange and every motor turns to the position it needs in the *home pose*. Leave it on while you do step 2.

### 2. The big arm

The **home pose** is the one in this picture: upper arm straight up, forearm and claw straight forward, claw open.

![The home pose](docs/images/render-big.png)

Every time you put a part on a motor, put it on in the home pose. The metal horns have little teeth, so get as close as you can.

1. Screw a metal horn to the turntable, both ends of `big_horn_plate`, and `big_hand` (M3 x 8).
2. The 25 kg motor goes in `big_tower`. The three MG996R go in `big_base` and `big_forearm`. Put the first one in `big_base` with its cable through a hole at the side. Screw the base onto the clamp from below (M3 x 10).
3. Press the turntable onto the motor and put the motor's own screw in the middle. Screw `big_tower` on top, with its motor already inside.
4. Put the elbow and wrist motors in `big_forearm`.
5. Put `big_horn_plate` on the shoulder and elbow motors. On the other side goes `big_pin_plate` with two pins (M3 x 6). Screw `big_spacer` in between.
6. Slide `big_hand` over the wrist motor, and push the third pin in from the other side.
7. Screw a small motor into `big_hand`. Put its plastic horn into the slot at the back of `big_palm`, and screw the palm on through the hole in the middle.
8. Screw the other small motor into the front of the palm. Put its horn into the slot of `big_claw_gear`, and push the gear on.
9. Slide the three fingers onto their posts, all opened the same way: their tips point sideways, not to the middle. Put `big_claw_plate` in front with three screws (M3 x 10). Close the claw by hand, slowly. If the tips don't meet, move a finger by one tooth.
10. Wrap a bit of rubber band around each fingertip, so things don't slip.
11. Put the nut in the clamp. Screw in the M8 screw with the knob (for a plain bolt, glue `big_screw_knob` to its head) and put the pad on top.

Press PLAY once to end the setup.

### 3. The small arm

![The small arm](docs/images/render-small.png)

1. Turn every potentiometer to its **middle** before you put it in. Screw them in with their nuts.
2. Push the next part onto each shaft in the home pose, and tighten it with a screw from the side (M3 x 10 for the thick parts, M3 x 6 for the thin ones).
3. Glue the MOVE button into the end of the handle. Put a rubber band between the trigger and the little hole above it, so it opens by itself.
4. Put the ESP32 and the motor board in the box with a little hot glue. The ESP32's pins point up.

### 4. Calibrate

Put the small arm in the home pose with the trigger let go, and hold **REC for 3 seconds**. The light stops blinking orange. You only do this once.

**Try it the first time with the claw empty and your hand on STOP.** If a joint goes the wrong way, change its 1 to -1 (or -1 to 1) in `src/config.h`: `POT_WAY` for the small arm or `MOTOR_WAY` for the big one.

## Be careful

- The motors are strong. Keep fingers out of the joints and the claw.
- **When you press STOP, the arm goes limp and sinks down.** Keep your hand and drinks out from under it.
- Don't lift more than 100 g, and never anything hot, sharp or breakable.
- The sensors only know where the *small* arm is. If something blocks the big arm, it keeps pushing, so press STOP.

## If something doesn't work

| Problem | Try this |
|---|---|
| The light blinks red very fast | Check the 4 wires SDA, SCL, VCC and GND to the motor board |
| It won't wake up | Blinking orange means it needs calibrating |
| The arm shakes or restarts | The supply is too weak, or a power wire is loose |
| A joint goes the wrong way | Change its sign in `src/config.h` |
| One joint jumps around | That potentiometer has a bad solder joint |
| The small arm falls over | Hold it, or tighten the screws on the shafts |

Open the serial monitor (115200) to see the angles of the small arm.

## What's in here

| Folder | What's inside |
|---|---|
| `src/` | The code. `Arm.cpp` is the brain, `main.cpp` talks to the parts, `config.h` has the pins |
| `hardware/` | `arm.py` (the CAD source, in CadQuery), STL files to print and STEP files, including both arms with the electronics |
| `simulator/` | The simulator |
| `test/` | Checks for the code. Run them with `python tools/build_sim.py --test` |
| `tools/` | Scripts that make the simulator and the wiring picture |
| [`BOM.csv`](BOM.csv) | The parts list |

## License

[MIT](LICENSE). The simulator uses [three.js](https://threejs.org), also MIT.
