import serial, time

def send(ser, cmd, wait=0.3):
    ser.reset_input_buffer()
    ser.write(cmd.encode("ascii"))
    time.sleep(wait)
    lines = []
    while ser.in_waiting:
        s = ser.readline().decode("ascii", errors="ignore").strip()
        if s:
            lines.append(s)
    return lines

with serial.Serial("COM3", 115200, timeout=0.5) as ser:
    time.sleep(0.5)

    # 1. Reset output mode to standard single-target speed + magnitude
    print("1. Setting standard output (O1, OS, OM, Oj)...")
    for c in ["O1", "OS", "OM", "Oj", "M>1\r"]:
        print(f"  {c.strip()} ->", send(ser, c, 0.2))

    # 2. Check Q2COUNT after t > 5s to confirm VCO stays locked
    print("\n2. Checking Q2COUNT & PowerMode:")
    for line in send(ser, "??", 0.4):
        if any(k in line for k in ["Q2COUNT", "PowerMode", "Clock", "MagnitudeMin"]):
            print(" ", line)

    # 3. Listen for 4 seconds of normal Doppler speed output
    print("\n3. Normal Doppler stream (4s - wave hand in front of gold antennas):")
    t0 = time.time()
    hits = 0
    while time.time() - t0 < 4.0:
        if ser.in_waiting:
            line = ser.readline().decode("ascii", errors="ignore").strip()
            if line:
                hits += 1
                print(f"  HIT [{hits}]: {line}")
        time.sleep(0.01)

    # 4. If still 0 hits, capture 2 raw FFT frames (OF) to inspect the IF signal directly
    if hits == 0:
        print("\n4. Zero Doppler hits — capturing raw FFT spectrum (OF) for 2 seconds...")
        ser.write(b"OF")
        t0 = time.time()
        fft_lines = 0
        while time.time() - t0 < 2.0 and fft_lines < 6:
            if ser.in_waiting:
                line = ser.readline().decode("ascii", errors="ignore").strip()
                if line:
                    fft_lines += 1
                    print(f"  FFT [{fft_lines}]: {line[:120]}{'...' if len(line) > 120 else ''}")
            time.sleep(0.01)
        ser.write(b"Of")  # Turn off FFT dump