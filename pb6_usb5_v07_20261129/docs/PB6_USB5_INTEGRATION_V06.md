# PB6 USB5 v06 — RESET/BOOT switch commonization

2026-11-29 JST. Base: pb6_usb5_v05_projectlogs_20261129.zip, SHA-256 005d79a2dc2e1dd3c8f989fceab7b0c4d28359de775d4b8e28c6657c1928a790. User reported raw ERC and netlist PASS at 15:53:00 JST.

## Change
- SW201 and SW301: XKB TS-1187A-B-A-B, C318884, SPST-NO, 5.1 x 5.1 x 1.5 mm; JLCPCB Basic, Economic/Standard SMT listing. Both remain FIT candidates. Prior TL3342 candidate retired for these two positions. Other BOM rows unchanged.
- Local original KiCad footprint PPSBoard:SW_XKB_TS-1187A-B-A-B; fp-lib-table uses KIPRJMOD; pad centers x=+/-3.0 mm, y=+/-1.875 mm, size 1.0 x 0.75 mm. The public UIAPduino Eagle PCB lists A/B on GND and C/D on RESET/D17. Convert Eagle Y-up to KiCad Y-down: A/B top = logical pad 2, C/D bottom = logical pad 1. Both duplicate pads per contact are intentional. No 3D model. Routing must connect both pads in each contact group; no reliance on the switch as a PCB jumper. Verify continuity against actual delivered parts before manufacture release.
- SW201 pin1=LDO_EN, pin2=GND; SW301 pin1=BOOT_SW, pin2=USB_DP. No change to switch circuit, wires, pin table, MCU pins, or other part specifications. 246 logical schematic terminals (237 named and 9 NC); physical switch solder lands are four per switch, not two.
- Existing v05 5V I/O and external-power constraint, 3.3V/100mA target, no additional backfeed circuit, and DNP policy preserved.

## Sources
- UIAPduino official BOM: https://www.uiap.jp/uiapduino/pro-micro/ch32v003/v1dot4
- Public Eagle board (package dimensions and SW1 contact nets, lines 2738-2742, 3401-3402, 3661-3662 in retrieved text): https://raw.githubusercontent.com/YuukiUmeta-UIAP/UIAP-Devices/main/UIAPduino/pro-micro/ch32v003/v1dot4/UIAPduino_Pro_Micro.brd
- XKB series drawing: https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf (text retrieved, screenshot failed; dimensions corroborated by UIAP board data; internal contact pairing inferred from that board, not independently measured).
- JLCPCB: https://jlcpcb.com/partdetail/C318884 (Basic listing; order-time stock/price not verified).

## Verification
Static: base manifest checked; all 246 logical pins derived from schematic coordinate/label stubs agree with unchanged pin table; 55 BOM entries match instance values, footprint and DNP; only two switch entries changed; 37 FIT, 18 DNP, 18 footprint types (17 standard, 1 local); local pad numbers/dimensions checked, embedded RESET_NO symbol matches external library. Synthetic XML correct and intentionally incorrect cases passed their expected outcomes. KiCad footprint parser, GUI render, real ERC/netlist, PowerShell 5.1, PCB DRC and actual switch continuity NOT_TESTED. Fabrication and power-up HOLD. F201/U201 sourcing and remaining R07/R08/R09/R10 tasks remain open.

## Windows validation
Extract into a new folder and run Test-PB6-USB5-V06.ps1 -ProjectRoot C:\Dropbox\my\circuit\pps_board. Logs under logs/validation with unique timestamp and GUID; retry preserved. Local footprint file checked for existence, not manufacturing suitability. No Git/install/flash operations.
