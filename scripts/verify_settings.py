import serial
import time
import sys

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM3"
BAUD = 115200

def send_cmd(ser, cmd, wait=0.25, cr=False):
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
    with serial.Serial(PORT, BAUD, timeout=0.25) as ser:
        ser.dtr = True
        ser.rts = True
        time.sleep(0.5)
        ser.reset_input_buffer()

        print("=== 1. Board & Firmware Check ===")
        for line in send_cmd(ser, "??", wait=0.4):
            print(" ", line)

        print("\n=== 2. Testing All OPS243-A v1.3.3 Settings ===")
        tests = [
            ("UM",    False, "Units -> m/s"),
            ("US",    False, "Units -> mph"),
            ("S2",    False, "Sample rate -> 20 ksps"),
            ("S=30",  True,  "Sample rate -> 30 ksps"),
            ("X2",    False, "FFT scale -> 2x"),
            ("X1",    False, "FFT scale -> 1x (default)"),
            ("M>50",  True,  "Min magnitude -> 50"),
            ("M>10",  True,  "Min magnitude -> 10"),
            ("R>1.0", True,  "Min speed -> 1.0"),
            ("R>0",   True,  "Min speed -> 0 (off)"),
            ("R<100", True,  "Max speed -> 100"),
            ("R<0",   True,  "Max speed -> off"),
            ("R+",    False, "Direction -> Inbound only"),
            ("R-",    False, "Direction -> Outbound only"),
            ("R|",    False, "Direction -> Both"),
            ("W0",    False, "Wait time -> 0 ms"),
            ("P2",    False, "Tx power -> -2 dB"),
            ("P0",    False, "Tx power -> Max (0 dB)"),
            ("OJ",    False, "JSON output -> ON"),
            ("Oj",    False, "JSON output -> OFF (ASCII)"),
            ("O1",    False, "Report count -> 1 target"),
            ("OS",    False, "Output speed -> ON"),
            ("OM",    False, "Output magnitude -> ON"),
            ("BL",    False, "Blanks -> OFF (motion only)"),
        ]

        for cmd, needs_cr, desc in tests:
            resp = send_cmd(ser, cmd, wait=0.2, cr=needs_cr)
            print(f"  {cmd:<6} | {desc:<30} -> {resp}")

        print("\n=== 3. Live Motion Test (5s — wave hand in front of gold patches) ===")
        t0 = time.time()
        hits = 0
        while time.time() - t0 < 5.0:
            line = ser.readline().decode("ascii", errors="ignore").strip()
            if line:
                hits += 1
                print(f"  [{hits}] {line}")
        print(f"\nDone: {hits} motion packets received.")

if __name__ == "__main__":
    main()