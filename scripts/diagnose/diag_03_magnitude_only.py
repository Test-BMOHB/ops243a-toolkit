import serial, time

with serial.Serial("COM3", 115200, timeout=0.5) as ser:
    time.sleep(0.5)
    # Only lower magnitude threshold and check Q2COUNT without touching PowerMode
    ser.write(b"M>5\r")
    time.sleep(0.2)
    ser.write(b"??")
    time.sleep(0.4)
    while ser.in_waiting:
        print("CFG:", ser.readline().decode("ascii", errors="ignore").strip())

    print("\nStreaming for 8 seconds (wave hand in front of antenna)...")
    t0 = time.time()
    while time.time() - t0 < 8.0:
        if ser.in_waiting:
            print("DATA:", ser.readline().decode("ascii", errors="ignore").strip())
        time.sleep(0.01)