# PPS_BOARD PB6 USB5 v04 — 3.3V external 100mA and signal protection review

- 2026-11-29 JST. Base: pb6_usb5_v03_20261129.zip, SHA-256 2a6aa4aecb7e5517c18aeda0e28de20edfb4317448f81f5561f267e339187b16.
- Base v03: user's Windows run 2026-11-29 14:55:39–14:55:47 JST passed manifest, BOM, 19 footprint file existence, raw ERC and XML netlist. Earlier log file lock was avoided by LOCALAPPDATA execution; locking process not identified.
- v04: REVIEW draft, static checks PASS; KiCad 10.0.8, Windows PowerShell 5.1, physical footprint compatibility, electrical tests NOT_TESTED. Fabrication and power-up HOLD.

## Decisions and changes

- User requirement: external 3.3V supply maximum 100mA. Interpret as sum across J501/J502. Board budget 30mA provisional; total target 130mA. Not a hardware current limiter or a guaranteed rating yet.
- User decision: follow WeAct and do not add dedicated reverse-feed prevention circuits. Retain J1 ADC divider and INA226; off-state CC/ADC injection remains unqualified. No external 3V3 injection or GPIO drive with power off.
- U201: XC6227C331MR-G (C216640), SOT-25/SOT-23-5, 3.3V, 700mA nominal capability, 1.7–6V operating input, 6.5V abs max. Datasheet SOT-25: pin1 VIN, 2 VSS, 3 CE, 4 NC, 5 VOUT. Existing net mapping unchanged. CE C-type internal pull-down means open is OFF; R201 10k from REG_IN to LDO_EN added, SW201 shorts CE to GND on press. At 5V RESET resistor current 0.5mA. CE high threshold 1.2V, CE current max 36.9uA at 6V/25C; 10k drop under those conditions 0.369V. Verify startup/reset/discharge with actual load.
- F201: MF-FSMF035X-2 (C116602), 350mA hold at 23C, 6V maximum, R1max 1.4ohm. Not a precise limiter. Check elevated temperature and actual board voltage, reset/fault behavior. LDO at 5V/130mA nominal dissipates 221mW; at 5.25V approximately 254mW excluding self-consumption. Board copper/thermal derating required. 6V input margin is much smaller than v03; D203 SMAJ6.0A DNP cannot be assumed to protect a 6.5V abs max LDO. J2 5V ONLY, transient review mandatory.
- C201 1uF and C202 4.7uF retained provisionally; XC6227 recommends 1uF input and 2.2uF output at 3.3V. Verify effective capacitance under DC bias and temperature; increase if necessary. C204/C205 unchanged. USB inrush remains unverified.
- R305/R306 (J1 CC), R309/R310 (J2 USB DM/DP): existing 0603 0R series links retained as baseline; alternate ASMD0603-010-30V C2982255 (100mA hold, 300mA trip, 30V, R1max 6ohm from catalog) recorded, not approved for production. Confirm manufacturer original, actual land dimensions, electrical impedance, thermal properties and communication. No extra series land needed.
- F307/F308 added between J2 CC1/CC2 and existing R303/R304 Rd resistors. Candidate JK-SMD0603-001 C2687114, 10mA hold / 30mA trip / 30V. 0R alternative for baseline. New CC1_PC_RD and CC2_PC_RD nets; existing D305/D306 DNP remain connector side. Check effective Rd incl PPTC resistance and both cable orientations. J1 CC placement unchanged. D301–D306 DNP maintained; no copied 220pF/zener. PPTC cannot guarantee pin overvoltage, ESD, reverse injection or short-to-VBUS protection.
- J504 remains DNP and upstream of F201; removal not authorized. No dedicated output switch, no actual PCB, no changes to firmware, root Git or old packages.

## Remaining gates

130mA exceeds the default USB 2.0 100mA pre-configuration budget. No load switch added; external 100mA only after host permits it, no full-load automatic compliance claim. Require external load sequencing or hardware gating decision, suspend (2.5mA condition), USB descriptor and inrush evaluation. Validate power before connecting actual PC or PD. Require current-limited bench supply, safe fixture, power/thermal/CC/USB tests; no deliberate shorts on PC. Verify 3V3 100mA output with voltage tolerance, temperature, input min/max, transient and reset behavior; actual total current including GPIO loads. Test USB CDC/ISP and PD GoodCRC/refresh at 0R baseline then alternate PPTCs (both orientations, no changes to proven FW). No fabrication authorization.

## Static validation

56 BOM items (37 FIT candidates, 19 DNP); 247 physical pins (238 named, 9 NC), 19 unique footprint identifiers. Parsed schematic symbols, labels and wire endpoints matched pin table; embedded symbols matched external library definitions; BOM value, footprint and DNP matched all 56 instances; no duplicate physical pin coordinates. Of 241 v03 endpoints only R303.1 and R304.1 change nets, six new endpoints. Synthetic XML verifier positive and altered-net negative tests passed; not actual KiCad output. Windows runner writes to unique LOCALAPPDATA path, bounded logging retry, preserves original exception. Actual Windows run not tested here. Prior ERC 0/0 cannot be inherited. Footprint existence does not prove fit.

## References

- XC6227 series datasheet (manufacturer document mirrored): https://www.allelcoelec.jp/datasheets.b5/XC6227C331MR-G.pdf (pp.3,5,9; text available, screenshot retrieval failed).
- https://www.lcsc.com/product-detail/C216640.html
- https://www.lcsc.com/product-detail/C116602.html
- https://www.uiap.jp/doc/UIAPduino-Pro-Micro-CH32V003-V1dot4-sch.pdf
- https://jlcpcb.com/partdetail/JK-SMD0603-001/C2687114
- https://jlcpcb.com/partdetail/Shenzhen_JDTFuse-ASMD0603_01030V/C2982255
