# PPS_BOARD PB6 USB5 v03 review package

Extract into a NEW folder. Do not overwrite v01/v02. See `docs/PB6_USB5_INTEGRATION_V03.md` for changes, verification scope and HOLD conditions.

Open `hardware/kicad/drafts/pb6_usb5_v03/pb6_usb5_review_v03.kicad_pro` in KiCad 10.0.8.
Run the included `Test-PB6-USB5-V03.ps1` in Windows PowerShell 5.1. It validates the manifest, checks footprint file existence, runs raw ERC and exports/compares XML netlist. No Git, flash or installation. Windows execution NOT_TESTED. Do not fabricate or power this review draft.
