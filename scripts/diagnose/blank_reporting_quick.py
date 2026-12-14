import serial, time

with serial.Serial("COM3", 115200, timeout=0.2) as ser:
    ser.dtr = True
    ser.rts = True
    time.sleep(0.5)
    ser.write(b"BZ")
    t0 = time.time()
    while time.time() - t0 < 5.0:
        line = ser.readline().decode("ascii", errors="ignore").strip()
        if line:
            print(line)