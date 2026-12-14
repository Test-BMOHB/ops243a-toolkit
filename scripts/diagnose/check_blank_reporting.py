import serial, time

with serial.Serial("COM3", 115200, timeout=0.2) as ser:
    ser.dtr = True
    ser.rts = True
    time.sleep(0.5)
    ser.reset_input_buffer()

    print("Enabling BZ (zero/blank reporting) and listening for 5s...")
    print("Wave your hand 6-12 inches in front of the gold patch antennas.\n")
    ser.write(b"BZ")

    t0 = time.time()
    count = 0
    while time.time() - t0 < 5.0:
        line = ser.readline().decode("ascii", errors="ignore").strip()
        if line:
            count += 1
            print(f"[{count}] {line}")
            if count >= 40:
                break

    if count == 0:
        print("\n0 lines received. Checking ??:")
        ser.write(b"??")
        time.sleep(0.4)
        while ser.in_waiting:
            print(" ", ser.readline().decode("ascii", errors="ignore").strip())