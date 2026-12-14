# OPS243-A toolkit

Scripts and notes for bringing up, resetting and troubleshooting an
OmniPreSense **OPS243-A** (Doppler radar, rev D6, WiFi variant, firmware 1.3.3)
over USB serial from a Windows PC.

## Setup

```
pip install pyserial
```

The radar enumerates as "IFX CDC" (COM3 on the original PC). Only one program
can hold the port at a time: close the browser serial terminal, PuTTY and any
other script before running these.

## Layout

| Path | What it does |
|---|---|
| `scripts/verify_settings.py` | Board info, then exercises every common setting, then a 5 s live motion test. This is the run that confirmed the radar works (`logs/2026-12-14_working_run.txt`). |
| `scripts/reset/factory_reset.py` | Sends `AX`, `A!`, `P!` to reset to factory defaults. This is what brought the radar back after it went silent. |
| `scripts/reset/apply_profile.py` | Applies a known-good profile, and with `--save` writes it to flash. |
| `scripts/diagnose/` | The "why is nothing streaming?" scripts, in the order they were tried. |
| `logs/` | Captured runs. |

## Saving settings

Settings changed by command live in RAM and are lost when power is removed.

```
python scripts/reset/apply_profile.py COM3 --save   # apply, then save to flash with A!
python scripts/reset/apply_profile.py COM3 --show   # print current state (`??`) -- run after a power cycle
```

`A!` saves the current values to flash. `A.` does **not** just read them: it
reloads the saved values into the running radar (and re-initializes USB).
`AX` resets to factory defaults. After saving, power-cycle the radar and run
`--show`: the radar boots from flash, so `??` then shows what was saved.

## Troubleshooting recipe (nothing streaming)

1. Close every other program that could hold the COM port.
2. Power-cycle the radar (unplug USB, wait 5 s, replug).
3. Query state: `??` and `P?`. Power mode should be `Active Continuously`; if it
   says Idle, send `PA`.
4. Remove filters: `M>0` (magnitude), `R>0`, `R<0`, `R|` (speed/direction).
5. Confirm output flags with `?O`: `OutputSpeed` should be enabled (`OS`).
6. Still silent: `python scripts/reset/factory_reset.py`, power-cycle, retest
   with `scripts/verify_settings.py`.
7. A `WARNING: NN percent data railed!` after boot means the receiver is
   saturating: check for a reflector in front of the antenna and the USB power.

## Gotchas learned the hard way

- **Do not send `?U`.** The units query is `U?`. `?U` started a WiFi-module OTA
  update, a watchdog reset and a silent radar.
- **Baud rate is ignored over USB.** USB CDC negotiates its own rate. Baud
  (`I1`..`I5`, `I?`) only matters on the UART pads.
- **UART and USB are exclusive.** With USB enumerated, UART reporting is off.
  A real baud test needs USB unplugged, power on the 5-24 V pad, and an adapter
  on RXD/TXD (check the pad voltage level first).
- **Numeric commands need a carriage return**: `M>20\r`, `R>1.0\r`, `S=30\r`.
- **`PP` is single-pulse mode, not continuous.** `PA` is continuous. (Some of the
  older diagnose scripts label `PP` wrongly.)
- **`Q0` is not a valid command on this firmware.** Use the magnitude filter
  (`M>n`) instead.
- Sample rate drives max speed and resolution: 10 ksps (`SX`, default) gives
  0.0605 m/s resolution, 30 ksps gives 0.1813 m/s but a higher speed limit.

## Hardware notes

- Board: OPS243-A, PCB rev D6, serial A24260003, USB + CW configuration.
- The WiFi module has its own header at the right edge of the board; leave it
  alone.
