# PPS_BOARD PB6 USB5 v04 review package

Extract into a NEW folder; retain v03. Open `hardware/kicad/drafts/pb6_usb5_v04/pb6_usb5_review_v04.kicad_pro` in KiCad 10.0.8. See `docs/PB6_USB5_INTEGRATION_V04.md` for changes, references, safety gates and static results. The prior v03 decision record is retained as history.

Run `Test-PB6-USB5-V04.ps1` using Windows PowerShell 5.1. Manifest, BOM count, footprint file existence, raw ERC 0/0 and exported XML netlist are verified in order; logs use unique LOCALAPPDATA directory. Windows execution and real KiCad verification NOT_TESTED here. No installation, Git changes or flashing. This is a review ZIP in the established PPS_BOARD layout, not a PD/PPS firmware KIT. Do not fabricate or power this draft.
