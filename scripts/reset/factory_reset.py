import serial, time

with serial.Serial("COM3", 115200, timeout=0.5) as ser:
    ser.dtr = True
    ser.rts = True
    time.sleep(0.5)
    ser.reset_input_buffer()

    for cmd in [b"AX", b"A!", b"P!"]:
        ser.write(cmd)
        time.sleep(0.4)
        while ser.in_waiting:
            print(cmd.decode(), "->", ser.readline().decode("ascii", errors="ignore").strip())