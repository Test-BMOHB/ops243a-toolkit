import serial
import serial.tools.list_ports
import time
import sys

PORT = "COM3"
BAUD = 115200

def find_ops243_port():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        desc = f"{p.description} {p.manufacturer}".lower()
        if any(k in desc for k in ["omnipresense", "stm", "infineon", "usb serial", "cdc"]):
            return p.device
    return ports[0].device if ports else None

def send_cmd(ser, cmd, wait=0.25, append_cr=False):
    ser.reset_input_buffer()
    payload = (cmd + ("\r" if append_cr else "")).encode("ascii")
    ser.write(payload)
    time.sleep(wait)
    lines = []
    while ser.in_waiting:
        line = ser.readline().decode("ascii", errors="ignore").strip()
        if line:
            lines.append(line)
    return lines

def main():
    port = sys.argv[1] if len(sys.argv) > 1 else (PORT or find_ops243_port())
    if not port:
        print("ERROR: No serial ports found. Check USB cable.")
        sys.exit(1)

    print(f"Connecting to {port} @ {BAUD} baud...")
    with serial.Serial(port, BAUD, timeout=0.5) as ser:
        time.sleep(0.5)
        ser.reset_input_buffer()

        # 1. Pause active data stream & query info
        print("\n--- 1. Pausing Stream & Querying Board Info ---")
        send_cmd(ser, "PI")  # Idle/Pause mode

        for cmd, label in [
            ("??", "Full Configuration Dump"),
            ("?P", "Product Part Number"),
            ("?V", "Firmware Version"),
            ("?B", "Build Timestamp"),
            ("?D", "Mfg Date"),
            ("?R", "Reset Reason"),
        ]:
            resp = send_cmd(ser, cmd)
            print(f"[{cmd}] {label}: {resp if resp else '(no response)'}")

        # 2. Test Doppler Radar Settings
        print("\n--- 2. Testing OPS243-A Doppler Configuration Commands ---")
        config_tests = [
            ("UM", False, "Set Units to Meters/sec (m/s)"),
            ("US", False, "Set Units to Miles/hour (mph)"),
            ("S2", False, "Set Sample Rate to 20 ksps"),
            ("S=30", True, "Restore Sample Rate to 30 ksps"),
            ("X<", False, "Halve FFT/Sample Size (512)"),
            ("X>", False, "Restore FFT/Sample Size (1024)"),
            ("M>50", True, "Set Min Magnitude Threshold to 50"),
            ("M>20", True, "Restore Min Magnitude Threshold to 20"),
            ("R>1.0", True, "Set Min Speed Filter to 1.0"),
            ("R>0", True, "Clear Min Speed Filter"),
            ("R<100", True, "Set Max Speed Filter to 100"),
            ("R<0", True, "Clear Max Speed Filter"),
            ("R+", False, "Filter Inbound Only"),
            ("R-", False, "Filter Outbound Only"),
            ("R|", False, "Enable Both Directions"),
            ("W0", False, "Set Wait Time Between Samples to 0 ms"),
            ("OS", False, "Enable Speed Reporting"),
            ("OM", False, "Enable Magnitude Reporting"),
            ("OJ", False, "Enable JSON Output Mode"),
            ("Oj", False, "Disable JSON Output Mode (Standard ASCII)"),
        ]

        for cmd, needs_cr, desc in config_tests:
            resp = send_cmd(ser, cmd, wait=0.2, append_cr=needs_cr)
            status = resp if resp else "ACK (no text echo)"
            print(f"  {cmd:<6} | {desc:<42} -> {status}")

        # 3. Wake RF Transceiver & Stream Live Detections
        print("\n--- 3. Waking BGT24 Transceiver & Streaming (Wave hand in front of antenna for 5s) ---")
        print("  PP (Continuous Power) ->", send_cmd(ser, "PP"))
        print("  P0 (Max Tx Power)     ->", send_cmd(ser, "P0"))
        print("  PA (Active Mode)      ->", send_cmd(ser, "PA"))

        start = time.time()
        packet_count = 0
        while time.time() - start < 5.0:
            if ser.in_waiting:
                line = ser.readline().decode("ascii", errors="ignore").strip()
                if line and not line.startswith("{"):
                    packet_count += 1
                    print(f"  DATA [{packet_count}]: {line}")
            time.sleep(0.01)

        if packet_count == 0:
            print("  WARNING: Still no packets. Check ?M / ?? power mode or lower M>5.")
        else:
            print(f"\nSUCCESS: Received {packet_count} live Doppler packets.")

if __name__ == "__main__":
    main()