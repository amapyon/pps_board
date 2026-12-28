# PPS_BOARD PB6 USB5 v05 review package

Extract into a NEW folder; retain v04. Open `hardware/kicad/drafts/pb6_usb5_v05/pb6_usb5_review_v05.kicad_pro` in KiCad 10.0.8. See `docs/PB6_USB5_INTEGRATION_V05.md` for changes, operating constraints and static results. Prior v03/v04 records retained as history.

J502 pin23 is direct PC_VBUS 5V I/O; pin22 GND. External 5V input ONLY with J2 cable physically unplugged. 5V output is not protected by F201. Do not connect both power sources.

Run `Test-PB6-USB5-V05.ps1` using Windows PowerShell 5.1. Manifest, BOM count, footprint file existence, raw ERC and exported XML netlist verified in order; logs use a unique directory under C:\Dropbox\my\circuit\pps_board\logs\validation (override with -ProjectRoot); Dropbox file-lock retries retained. Windows and real KiCad execution NOT_TESTED here. Review ZIP in established PPS_BOARD layout, not a PD/PPS firmware KIT. No installation, Git changes or flashing. Do not fabricate or power this draft.
