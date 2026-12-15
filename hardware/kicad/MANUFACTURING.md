# A1 manufacturing package

The placement preview is unrouted and is **not** a manufacturing design.
Do not upload the preview board to a fabrication service.

Once the exact routed PCB has passed mechanical/electrical review, bench
prototype fabrication can be explicitly approved by the responsible reviewer.
An approval record (not present in this revision) must identify the reviewer,
date, exact SHA-256 digests of the board and schematic, and affirmative
mechanical_review, electrical_review, bench_only and fabrication_approved fields.
Any change to either file invalidates that approval.

Run from the repository root with KiCad 10 installed:

    python3 scripts/export_a1_manufacturing.py output/Gerber-A1.zip

The exporter requires the native PCB in hardware/kicad, runs schematic ERC
and PCB DRC including schematic parity, and stops on violations. It exports
top/bottom copper, mask, silkscreen, board outline and Excellon drill files
into a new ZIP; no existing ZIP is overwritten. No Gerbers are generated
from the temporary placement artifact.

Before ordering, inspect the archive in a Gerber viewer and confirm dimensions,
outline, plated and non-plated holes, antenna exclusion and contact separation.
Choose fabrication stackup and tolerances after reviewing the actual routed PCB.
The current nominal proposal is two-layer FR4, 1.6 mm, 35 µm copper.

Stencil, assembly BOM, placement CSV and STEP output are separate future
deliverables, requiring exact component selections and orientation checks.
This export is manufacturer-neutral; individual vendor upload conventions
must be verified at ordering time. Bench fabrication approval is not approval
to connect to a heating appliance or to switch mains.
