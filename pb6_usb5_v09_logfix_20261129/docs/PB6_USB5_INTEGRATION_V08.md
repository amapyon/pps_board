# PB6 USB5 v08 — board power pins

2026-11-29. Base v07 SHA-256: 9d4a6b4f996b4a2928316576e1b21e86a8cbb580cba06e5b4ba3d7816c5773e8. User v07 ERC/netlist PASS 16:32:15.340 JST.

User decision: no J401 or J503 terminal blocks; use board pins. Design choice: extend both 2.54mm headers to 25 pins, retain DNP and every old pin 1–23. Move J401.1 to J501.24 I_IN, J401.2 to J501.25 I_OUT, J503.2 to J502.24 GND, J503.1 to J502.25 PD_VBUS. Ground between 5V and PD_VBUS. No new short between power nets; INA226 shunt remains independent. J402/J403 and SDI retained. Direct J502.23 5V I/O requires J2 unplugged when externally powered. 3V3 external total 100mA unchanged.

PCB constraints: row pitch 17.78mm fixed, width 20.32mm candidate, pin1–25 center distance 60.96mm; length reconsider after real placement. Both USB ports on opposite ends as prior proposal. Old PB8-02 v01 generator uses v07 and terminal blocks; superseded, do not use. Need updated generator and real footprint layout after v08 validation. Power pins to be visibly labeled and kept near PD end. Verify selected header/socket, solder, PCB copper and return path for 3A; no breadboard load current, no rating guarantee. I_IN and I_OUT may be at PD voltage, not GPIO. No additional reverse feed protection. No branch fuse. Fabrication/power-up HOLD.

Static checks: base archive+manifest, S-expression parenthesis balance, 53 BOM references, footprints and DNP flags, 246 pin instance mappings, retained 242 logical net table entries, eight removed and eight added wire/label objects, new header pin definitions/coordinates and local symbol equality, all non-header instances unchanged except project name, synthetic netlist verifier positive/negative. Actual KiCad ERC/netlist and PCB DRC not run. No Git operations.
