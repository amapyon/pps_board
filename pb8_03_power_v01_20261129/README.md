# PB8-03 v01 — partial power routing candidate

Baseline: verified PB8-02 v05, 2026-11-29 21:25 JST. Board 20.32 × 81.28 mm; header spacing 17.78 mm. 53 components, 246 logical pins. No component changes or rule changes. All original board content preserved, with new segment/via records only.

- I_IN/I_OUT: 1.5 mm front tracks to R401; Kelvin branches deferred.
- J1/J2 VBUS: two separate pad escapes to back-side 1.5 mm tracks and header. 0.35/0.55 mm fanouts and one 0.8/0.4 mm via per land. Not a 3 A qualification. Current sharing and return path pending.
- Local PC_VBUS, REG_IN, 3V3 rail and decoupling connections: see routing_pairs.csv. Three local grounds use back-side links; no continuous ground plane yet. PD voltage sensing, other power branches, full GND, USB/CC, Kelvin and GPIO pending.
- The geometric search used actual pad shapes and layer obstacles, with conservative 0.22 mm copper, 0.26 mm hole and 0.405 mm edge checks (approximation). KiCad DRC not executed here. No fabricated verification.
- Windows: keep source v09 logfix ZIP and v05 ZIP and generated v05 board at original locations. Extract to a fresh folder and run Build-PB8-03.ps1 -ProjectRoot C:\Dropbox\my\circuit\pps_board. It checks hashes, copies a new draft, checks exact routing-only diff, runs ERC/netlist/footprint and DRC. New non-silk violations or lack of reduced unconnected items fail the partial gate. Unique logs under project logs/validation. No edits to existing files; no fabrication or power-up, no git operations.
- Upload output draft and logs together for review before continuing. Copper widths, thermal design, current capacity, GND continuity, signal routing and USB land qualification remain unverified.
