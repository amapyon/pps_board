# PPS_BOARD PB6 USB5 v09 review package

Extract into a NEW folder; retain v08. Move 5V I/O from J502.23 to J502.2 (J2 end, adjacent GND pin1); move 3V3 from J502.2 to J502.23. J501.2 retains 3V3 on J2 end. All GPIO, J501.24 I_IN, J501.25 I_OUT, J502.24 GND and J502.25 PD_VBUS unchanged. Header pin1 end must face J2. Direct PC_VBUS before F201, no branch fuse/source selector. External regulated 5V input ONLY with J2 physically unplugged. 3V3 external total 100mA. PD_VBUS and PC_VBUS independent. No breadboard load current; 3A target not guaranteed. Fabrication/power-up HOLD.

Open `hardware/kicad/drafts/pb6_usb5_v09/pb6_usb5_review_v09.kicad_pro` in KiCad. Run `Test-PB6-USB5-V09.ps1 -ProjectRoot C:\Dropbox\my\circuit\pps_board`. Logs project-root logs/validation. Windows/KiCad execution not performed. v08 not independently reported PASS. Old PB8-02 v01 placement generator is superseded; do not run. See docs/PB6_USB5_INTEGRATION_V09.md.
