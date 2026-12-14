import serial
import time

PORT = "COM3"
BAUD = 115200

def cmd(ser, c, wait=0.25, cr=False):
    ser.reset_input_buffer()
    ser.write((c + ("\r" if cr else "")).encode("ascii"))
    time.sleep(wait)
    lines = []
    while ser.in_waiting:
        s = ser.readline().decode("ascii", errors="ignore").strip()
        if s:
            lines.append(s)
    return lines

with serial.Serial(PORT, BAUD, timeout=0.5) as ser:
    time.sleep(0.5)
    ser.reset_input_buffer()

    print("1. Checking current output flags & waking radar...")
    print("  PA ->", cmd(ser, "PA"))
    print("  P0 ->", cmd(ser, "P0"))
    print("  OS ->", cmd(ser, "OS"))          # Enable Speed output
    print("  OM ->", cmd(ser, "OM"))          # Enable Magnitude output
    print("  Oj ->", cmd(ser, "Oj"))          # Plain ASCII (non-JSON) output
    print("  M>1 ->", cmd(ser, "M>1", cr=True)) # Lowest possible magnitude threshold
    print("  R>0 ->", cmd(ser, "R>0", cr=True)) # No min speed filter
    print("  R|  ->", cmd(ser, "R|"))           # Both directions

    print("\n2. Verifying active state via ??:")
    for line in cmd(ser, "??", wait=0.4):
        print(" ", line)

    print("\n3. Listening to RAW serial stream for 6 seconds (wave hand 6-12 in. in front of gold patches)...")
    t0 = time.time()
    count = 0
    while time.time() - t0 < 6.0:
        if ser.in_waiting:
            raw = ser.readline().decode("ascii", errors="ignore").strip()
            if raw:
                count += 1
                print(f"  [{count}] {raw}")
        time.sleep(0.01)

    if count == 0:
        print("\n4. Zero speed packets. Testing raw ADC/FFT/Diagnostic output commands (O4, OF, O?)...")
        for test_c in ["O?", "O4", "OF"]:
            print(f"  {test_c} ->", cmd(ser, test_c, wait=0.4))
        t0 = time.time()
        while time.time() - t0 < 3.0:
            if ser.in_waiting:
                raw = ser.readline().decode("ascii", errors="ignore").strip()
                if raw:
                    print("  RAW:", raw)
            time.sleep(0.01)