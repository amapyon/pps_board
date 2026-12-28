# PPS_BOARD PB6 USB5 v07 review package

Extract into a NEW folder; retain v06. Open `hardware/kicad/drafts/pb6_usb5_v07/pb6_usb5_review_v07.kicad_pro` in KiCad 10.0.8. F201 changed to BORN SMD0603-035/06N (C2687876). U201 and all electrical connections remain unchanged. See `docs/PB6_USB5_INTEGRATION_V07.md`.

J502 pin23 is direct PC_VBUS 5V I/O; pin22 GND. External 5V input ONLY with J2 cable physically unplugged. 5V output is not protected by F201. Do not connect both sources.

Run `Test-PB6-USB5-V07.ps1` in Windows PowerShell 5.1. Logs: project-root logs/validation; -ProjectRoot override supported. Static checks only in authoring environment; real KiCad/Windows not tested for v07. No install, Git, flash or fabrication. HOLD.
