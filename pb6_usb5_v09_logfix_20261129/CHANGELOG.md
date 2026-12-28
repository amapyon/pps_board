# v09 logfix -- 2026-11-29
- Replace Add-Content with buffered status log and bounded retry using .NET CreateNew file streams. Preserve validation checks, hardware files, log directory, original failure, and earlier logs. No design revision. Windows execution pending.

# v09 -- 2026-11-29
- Swap J502 pin2 and pin23: 5V I/O at J2 end, 3V3 at pin23. All other pin mappings, components and footprints unchanged. Pin1 end faces J2.
- v08 validation not reported. Validate v09; fabrication/power-up HOLD.

# v08 -- 2026-11-29
- Remove J401/J503; transfer four terminals to J501/J502 pins 24/25, both 1x25. All other nets and mount states unchanged. 53 parts, 37 FIT, 16 DNP; 246 logical pins; 17 footprint types.
- PCB placement v01 superseded, new placement required. Fabrication/power-up HOLD.

# v07 -- 2026-11-29
- F201 only: BORN SMD0603-035/06N (C2687876). Retain 0603 footprint as a candidate pending exact land review. No topology, pin mapping, mount status or other component change. U201 unchanged.
- Maintain v06 verification criteria and project-root log location. Fabrication/power-up HOLD.

# v06 — 2026-11-29
- SW201/SW301 use XKB TS-1187A-B-A-B, C318884; add project-local footprint and library table. Retain all logical connections. Update BOM and validation runner for local footprint.
- Retain v05 project log location and all other design decisions. Fabrication/power-up HOLD.

# v05 — 2026-11-29
- Delete J504; add direct PC_VBUS 5V I/O as J502 pin23, beside GND pin22.
- Both GPIO headers 1x23; retain DNP THT policy and all existing pin assignments.
- No new source selection or reverse-feed circuit. J2 must be physically unplugged during external power input.
- Retain v03/v04 records and v04 electrical gates; update verification. Fabrication/power-up HOLD.

## v05 projectlogs revision

- Change only validation log destination to project-root logs/validation; preserve unique per-run directories and existing file-lock retries. No circuit, BOM, pin mapping or validation criteria changes. Original v05 ZIP retained. Windows execution not tested.
