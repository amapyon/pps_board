# PPS_BOARD PB6 USB5 v06 review package

Extract into a NEW folder; retain v05. Open `hardware/kicad/drafts/pb6_usb5_v06/pb6_usb5_review_v06.kicad_pro` in KiCad 10.0.8. SW201/SW301 use XKB TS-1187A-B-A-B (C318884) with project-local footprint. See `docs/PB6_USB5_INTEGRATION_V06.md` for sources and review gates.

J502 pin23 is direct PC_VBUS 5V I/O; pin22 GND. External 5V input ONLY with J2 cable physically unplugged. 5V output is not protected by F201. Do not connect both sources.

Run `Test-PB6-USB5-V06.ps1` in Windows PowerShell 5.1. Logs: project-root logs/validation; -ProjectRoot override supported. This package has not been run in real KiCad or Windows. No install, Git, flash or fabrication. HOLD.
