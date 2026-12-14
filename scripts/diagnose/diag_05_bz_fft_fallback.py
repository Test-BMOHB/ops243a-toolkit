import serial, time

with serial.Serial("COM3", 115200, timeout=0.2) as ser:
    time.sleep(0.5)
    ser.reset_input_buffer()

    # Reset output flags, enable blank/zero reporting (BZ), lowest magnitude filter
    for c in [b"PA", b"O1", b"OS", b"OM", b"Oj", b"BZ", b"M>1\r"]:
        ser.write(c)
        time.sleep(0.15)
        while ser.in_waiting:
            print("ACK:", ser.readline().decode("ascii", errors="ignore").strip())

    print("\nListening for 5 seconds (wave hand in front of gold patches)...")
    t0 = time.time()
    lines = 0
    while time.time() - t0 < 5.0:
        raw = ser.readline().decode("ascii", errors="ignore").strip()
        if raw:
            lines += 1
            print(f"[{lines}] {raw}")
            if lines >= 40:  # Cap output so console doesn't flood
                break

    if lines == 0:
        print("\n0 lines even with BZ enabled. Trying raw FFT dump (OF) for 2s...")
        ser.write(b"OF")
        t0 = time.time()
        while time.time() - t0 < 2.0:
            raw = ser.readline().decode("ascii", errors="ignore").strip()
            if raw:
                print("FFT:", raw[:120])
        ser.write(b"Of")