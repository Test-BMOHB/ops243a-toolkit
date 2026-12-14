"""Apply a known-good settings profile to an OPS243-A and (optionally) save it.

Usage:
    python apply_profile.py                 # apply to RAM only, port COM3
    python apply_profile.py COM5            # different port
    python apply_profile.py COM3 --save     # apply, then save to flash with A!
    python apply_profile.py COM3 --show     # print the radar's current state (??); run after a power cycle

RAM-only settings are lost at power-down. --save writes them to flash so they
survive a power cycle. Close any other program using the COM port first
(browser serial terminal, PuTTY, other scripts).

NOTE: untested against hardware when written. Check the printed read-back.
"""
import sys
import time

import serial

BAUD = 115200  # ignored over USB CDC; matters only on the UART pads

# (command, needs_carriage_return, description)
# Commands with a number after them (M>, R>, R<, S=) need a CR to terminate.
PROFILE = [
    ("PA",    False, "Active power mode (continuous)"),
    ("P0",    False, "Max TX power"),
    ("UM",    False, "Units: m/s"),
    ("SX",    False, "Sample rate 10 ksps (factory default)"),
    ("S>",    False, "Buffer size 1024 (factory default)"),
    ("M>20",  True,  "Min magnitude 20 (what the radar reported at factory state)"),
    ("R>0",   True,  "No minimum speed filter"),
    ("R<0",   True,  "No maximum speed filter"),
    ("R|",    False, "Report both directions"),
    ("O1",    False, "One target per report"),
    ("OS",    False, "Speed output on"),
    ("OM",    False, "Magnitude output on"),
    ("Oj",    False, "ASCII output (JSON off)"),
    ("BL",    False, "Report only when motion is detected"),
]


def send(ser, cmd, cr=False, wait=0.25):
    ser.reset_input_buffer()
    ser.write((cmd + ("\r" if cr else "")).encode("ascii"))
    time.sleep(wait)
    lines = []
    while ser.in_waiting:
        line = ser.readline().decode("ascii", errors="ignore").strip()
        if line:
            lines.append(line)
    return lines


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    port = args[0] if args else "COM3"

    with serial.Serial(port, BAUD, timeout=0.3) as ser:
        ser.dtr = True
        ser.rts = True
        time.sleep(0.5)
        ser.reset_input_buffer()

        if "--show" in flags:
            # After a power cycle the radar boots from flash, so ?? shows the saved values.
            print("Current state (??). After a power cycle this is what was saved to flash:")
            for line in send(ser, "??", wait=0.6):
                print(" ", line)
            return

        print(f"Applying profile on {port} (RAM only)...")
        for cmd, cr, desc in PROFILE:
            resp = send(ser, cmd, cr=cr)
            print(f"  {cmd:<5} {desc:<58} -> {resp}")

        print("\nCurrent state (??):")
        for line in send(ser, "??", wait=0.6):
            print(" ", line)

        if "--save" in flags:
            print("\nSaving to flash (A!)...")
            print(" ", send(ser, "A!", wait=0.6))
            print("\nPower-cycle the radar, then run with --show to confirm the values persisted.")
        else:
            print("\nNot saved. Re-run with --save to keep these across power cycles.")


if __name__ == "__main__":
    main()
