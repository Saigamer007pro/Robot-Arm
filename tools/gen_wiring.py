"""Draws docs/images/wiring.svg. The pins come from src/config.h, so the two always match."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = open(os.path.join(ROOT, "src", "config.h"), encoding="utf8").read()
P = lambda name: "D" + re.search(rf"PIN_{name}\s+(\d+)", cfg)[1]
POTS = [int(v) for v in re.search(r"POT_PIN\[6\]\s*=\s*\{([^}]*)\}", cfg)[1].split(",")]
pot = lambda i: {36: "VP (36)", 39: "VN (39)"}.get(POTS[i], f"D{POTS[i]}")

INK, PAPER, RED, BLACK = "#20242b", "#fffaf0", "#c9431f", "#20242b"
COLOURS = ["#1f77b4", "#c67b1c", "#1d8a5f", "#7b5cc4", "#c92f6b", "#5b6f2a"]
out = []


def text(x, y, s, size=14, anchor="start", bold=False, fill=INK):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\"bold\"" if bold else ""}>{s}</text>')


def card(x, y, w, h, title, fill=PAPER):
    dark = fill == INK
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
    text(x + w / 2, y + 26, title, 15, "middle", True, "#fff" if dark else INK)


def wire(points, colour, width=4):
    out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in points)}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round"/>')


W, H, ROW = 1180, 900, 30
EX, EW = 480, 220                     # the ESP32
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Verdana, sans-serif"><rect width="{W}" height="{H}" fill="#e9e4d8"/>')

names = ["Turn", "Shoulder", "Elbow", "Wrist", "Twist", "Trigger"]
card(40, 40, 280, 50 + ROW * 6 + 6, "6 potentiometers: middle leg")
y0 = 84
left = [(n, pot(i)) for i, n in enumerate(names)]
for i, (n, pin) in enumerate(left):
    y = y0 + i * ROW
    text(300, y + 5, n, 14, "end")
    wire([(320, y), (EX, y)], COLOURS[i])
    text(EX + 14, y + 5, pin, 14, fill="#fff")
by = 320
card(40, by - 44, 280, 50 + ROW * 4 + 6, "Buttons: one leg each")
for i, (n, pin) in enumerate([("MOVE (on the handle)", P("MOVE")), ("REC", P("REC")), ("PLAY", P("PLAY")), ("STOP, contact NO", P("STOP"))]):
    y = by + i * ROW
    text(300, y + 5, n, 14, "end")
    wire([(320, y), (EX, y)], COLOURS[i])
    text(EX + 14, y + 5, pin, 14, fill="#fff")

rx, rw = 860, 280
card(rx, 40, rw, 50 + ROW * 5 + 6, "Motor board (PCA9685)")
for i, (n, pin, c) in enumerate([("GND", "GND", BLACK), ("SCL", P("SCL"), COLOURS[0]), ("SDA", P("SDA"), COLOURS[1]), ("VCC", "3V3", "#d98b1a"), ("V+", "VIN", RED)]):
    y = y0 + i * ROW
    text(rx + 20, y + 5, n)
    wire([(EX + EW, y), (rx, y)], c)
    text(EX + EW - 14, y + 5, pin, 14, "end", fill="#fff")
card(rx, by - 44, rw, 50 + ROW * 4 + 6, "Light (KY-016)")
for i, (n, pin, c) in enumerate([("GND or -", "GND", BLACK), ("R", P("LED_R"), COLOURS[0]), ("G", P("LED_G"), COLOURS[1]), ("B", P("LED_B"), COLOURS[2])]):
    y = by + i * ROW
    text(rx + 20, y + 5, n)
    wire([(EX + EW, y), (rx, y)], c)
    text(EX + EW - 14, y + 5, pin, 14, "end", fill="#fff")

i0 = len(out)
card(EX, 40, EW, 410, "ESP32 (30 pins)", INK)         # goes behind its labels
box = out[i0:]
del out[i0:]
first = next(i for i, o in enumerate(out) if o.startswith("<text") and "potentiometers" in o) - 1
out[first:first] = box

text(W / 2, 500, "The other legs", 16, "middle", True)
text(W / 2, 524, "Every potentiometer: one outside leg to 3V3 and the other to GND. Every button and STOP's NO contact: the second leg to GND.", 14, "middle")
text(W / 2, 546, "Take this 3V3 and GND from the VCC and GND pins at the free end of the motor board, and go from part to part with one wire.", 14, "middle")

py = 590
text(W / 2, py, "Power for the motors", 16, "middle", True)
boxes = [(40, "6 V supply", "5 A"), (290, "Power socket", "screw terminals"), (540, "STOP", "contact NC"), (790, "Motor board", "green terminal")]
for x, a, b in boxes:
    out.append(f'<rect x="{x}" y="{py + 22}" width="180" height="80" rx="8" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
    text(x + 90, py + 56, a, 15, "middle", True)
    text(x + 90, py + 80, b, 13, "middle")
wire([(220, py + 62), (290, py + 62)], INK, 6)
wire([(470, py + 46), (540, py + 46)], RED, 6)
wire([(720, py + 46), (790, py + 46)], RED, 6)
text(755, py + 38, "+", 16, "middle", True, RED)
wire([(440, py + 102), (440, py + 124), (830, py + 124), (830, py + 102)], BLACK, 6)
text(635, py + 144, "-", 18, "middle", True)
out.append(f'<rect x="1010" y="{py + 22}" width="130" height="80" rx="8" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
text(1075, py + 56, "Capacitor", 15, "middle", True)
text(1075, py + 80, "if the board has none", 11, "middle")
wire([(970, py + 46), (1010, py + 46)], RED, 4)
wire([(970, py + 80), (1010, py + 80)], BLACK, 4)

my = 776
text(W / 2, my, "Motors: plug them into the motor board, brown or black wire to GND (the edge of the board)", 15, "middle", True)
for i, n in enumerate(["0: turn", "1: shoulder", "2: elbow", "3: wrist", "4: twist", "5: claw"]):
    x = 40 + i * 185
    out.append(f'<rect x="{x}" y="{my + 18}" width="170" height="40" rx="8" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
    text(x + 85, my + 43, n, 14, "middle")
text(W / 2, my + 92, "Never connect 6 V to 3V3 or VCC. Check + and - twice before you switch it on.", 15, "middle", True, RED)
out.append("</svg>")
open(os.path.join(ROOT, "docs", "images", "wiring.svg"), "w", encoding="utf8", newline="\n").write("\n".join(out) + "\n")
print("docs/images/wiring.svg written")
