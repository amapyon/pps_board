# PPS_BOARD PB6 USB5 v05 — 5V bidirectional header pin

- Date: 2026-11-29 JST. Base: pb6_usb5_v04_20261129.zip, SHA-256 cf42a046fe56820823f74c15886ee05ca8a40d2f600a72db9c5edc6f3f4d1df0.
- v04 user validation: 2026-11-29 15:32:44.883–15:32:52.029 JST, manifest, BOM and 19 footprint files (existence only), KiCad raw ERC and XML netlist PASS. Fabrication/power-up HOLD.
- v05 REVIEW draft; static checks PASS. Actual KiCad/PowerShell execution, physical footprints, PCB, electrical tests NOT_TESTED.

## Decision and implementation

User requires a 5V input/output pin as part of the MCU board, without power selection. Supersedes v04 J504 output-only DNP decision and earlier USB-only supply requirement. Delete J504 and its two wire stubs/labels; do not add J505, JP201, automatic source selection, or dedicated reverse-feed prevention. J502 pin23 is 5V, direct PC_VBUS upstream of F201, pin22 is existing GND. J501 and J502 both 1x23 2.54mm. Pin position chosen to preserve every existing pin and equalize header lengths. Existing THT DNP policy retained (pads are required; header soldering/user assembly separate). Silkscreen 5V and GND required at PCB stage; PCB not yet present. J503 PD output unaffected. All other component values, pin nets, assembly flags and protection decisions unchanged.

## Operating constraints / required tests

- USB supply: J2 connected, external source must NOT drive 5V pin. 5V output is raw USB VBUS, not regulated and not protected by F201; output load plus board and 3V3 loads must stay within allowed USB current. No 5V output current rating approved yet.
- External supply: J2 cable must be physically unplugged before applying regulated 5V (4.75–5.25V provisional) to J502.23/GND. Use current-limited supply and correct polarity. J2 VBUS contacts are energized from external supply; never connect J2 to a host, charger or other USB device while externally powered. Disconnect external supply before connecting J2. No simultaneous supply, hot switching, or reverse-feed protection at the 5V pin. LDO reverse-current protection does not isolate this direct net.
- F201 protects the downstream regulator path only, not J2-to-header path. Never connect PD_VBUS to PC_VBUS. GND common. Do not inject 3V3 or drive GPIO while board off. No USB communication in external supply mode; PD standalone control depends on firmware and remains to be tested.
- External 3V3 output total 100mA target, board budget 30mA provisional. Existing v04 USB enumeration/suspend/inrush, LDO thermal/transient, CC/ADC backfeed and PPTC/USB/PD verification gates remain. No automatic USB budget compliance claim. No actual hardware test or manufacture approval.
- Before prototype approval: with all supplies disconnected verify continuity of J502.23 to J2 VBUS/F201 input and isolation from PD_VBUS/3V3 (no direct short), polarity and footprints. With current-limited fixture (not host) verify 5V input operation, 3V3 regulation and reset, load and thermal checks; separately test USB supply and output within source budget. No deliberate host short or simultaneous sources. Check board pinout and silkscreen before fabrication.

## Static validation

55 BOM items (37 FIT candidates, 18 DNP), 246 physical pins (237 named, 9 NC), 18 unique footprint identifiers. Schematic pin coordinates, labels, stubs, pin names and nets matched CSV; BOM values, footprints, DNP matched all instances. Embedded and external symbols agree; no duplicate physical pin coordinates. Compared to the verified v04 ZIP: J504.1/.2 deleted, J502.23 added, all other 245 physical pin table entries identical; only J502 BOM row changed among surviving parts. Synthetic XML verifier positive and altered-net negative cases passed. Manifest verified after packaging. Actual KiCad 10.0.8 and Windows PowerShell 5.1 must be rerun; logs in a unique project logs\validation path (default project root C:\Dropbox\my\circuit\pps_board); historical v03/v04 records unchanged. No Git or installation changes. Fabrication/power-up HOLD.
