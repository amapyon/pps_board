# PB6 USB5 v07 — F201 procurement substitution

## Baseline and approval
- Base: pb6_usb5_v06_20261129.zip, SHA-256 cc2c05000dcfc27736a6387d90dd14098c1617562ecedbeb2326197842b43f44.
- User supplied v06 validation PASS at 2026-11-29 16:07:30.812 +09:00. This does not validate v07 or authorize manufacturing.
- User approved proceeding with F201 substitution and retention of U201. No other design changes.

## Change
- F201: Bourns MF-FSMF035X-2 / C116602 -> BORN SMD0603-035/06N / C2687876.
- 350mA hold, 750mA trip, 6V maximum, 35A maximum fault current, Ri min 0.2 ohm, R1max 1 ohm. Maximum trip time 0.10s at 8A, not at 750mA; actual USB-limited fault behavior remains unverified.
- Footprint candidate unchanged: Fuse:Fuse_0603_1608Metric. Manufacturer series data gives body envelope 1.45–1.85 x 0.65–1.05 mm (035N family). Exact recommended land geometry and installed KiCad 10 footprint comparison NOT VERIFIED; PDF screenshot retrieval failed. Do not release PCB before resolving this gate. No custom footprint invented.
- JLCPCB catalog snapshot: Extended, 2843 stock, USD 0.0471 at 1+; actual allocation/price at order not guaranteed.
- U201 XC6227C331MR-G / C216640 retained; direct JLCPCB procurement or sourcing remains unconfirmed.

## Retained design gates
- F201 pin1 PC_VBUS, pin2 REG_IN. J502 pin23 PC_VBUS direct, pin22 GND. External 5V input only with J2 physically unplugged. Direct 5V output bypasses F201. No source selector or additional reverse-feed protection.
- 3.3V external output 100mA aggregate; 30mA board budget provisional. Verify USB configuration/suspend current, LDO transients, thermal behavior, effective capacitor values, PPTC derating and fault coordination.
- SW201/SW301 and the v06 project-local footprint unchanged. USB-C and INA226 footprint checks pending. All prior risk gates remain.

## Static verification
- Baseline ZIP and all manifest file hashes verified.
- Schematic change is reversible byte-for-byte: F201 value and project instance name only. Pin table and all symbol/footprint files unchanged byte-for-byte.
- BOM change limited to F201 value, LCSC and status; 55 parts, 37 FIT candidate, 18 DNP, 18 footprint types. 246 logical terminals (237 connected, 9 NC). No PCB file.
- S-expression syntax check, BOM/instance comparison, synthetic netlist positive and negative cases checked. Not actual KiCad ERC/netlist, PowerShell, or hardware verification.
- Run Test-PB6-USB5-V07.ps1 -ProjectRoot C:\Dropbox\my\circuit\pps_board. Logs in logs/validation/PB6_V07_<timestamp>_<GUID>. Existing retry logic unchanged. No Git or installation operations. Fabrication/power-up HOLD.

## Sources (2026-11-29)
- https://jlcpcb.com/partdetail/C2687876
- https://www.lcsc.com/product-detail/C2687876.html
- https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/11/C2687879.pdf (BORN SMD0603 series, rev 2018, electrical table and 035N family data; PDF text only, image retrieval failed)
- https://kicad.github.io/footprints/Fuse.html (generic footprint listing, not exact local geometry)
