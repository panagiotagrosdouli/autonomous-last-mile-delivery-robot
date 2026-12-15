# HERMES provisional hardware screening — 2026-12-15

Not a purchase order. No requirements signed, no physical hardware or integration verified. Prices are planning allowances or retailer displayed prices as individually labeled; VAT basis and shipping to Greece require confirmation. Three configurations retain the same safety review. Economy is indoor only; none approved for public operation.

## Drive sizing
Existing provisional assumptions: 25 kg gross, 8° grade, 0.12 m wheel radius, 0.5 m/s, 0.3 m/s², Crr=0.03, efficiency 0.7, two driven wheels, 35 W auxiliary, 2 h, 1.5 factor, 24 V, 80% usable energy. Analytical constant-uphill estimate, not measurements. Run python -m hardware.drive_screen.

Results: 39.789 wheel rpm, 41.418 N steady force, 48.918 N accelerating force, 3.728 Nm steady design torque and 4.403 Nm acceleration design torque per wheel, 64.584 W estimated steady electrical load, 242.191 Wh nominal energy budget (10.091 Ah at nominal 24 V). Average pack current 2.691 A is NOT peak/stall current and must not size protection or drivers. Aux loads 25/35/55 W give 204.69/242.19/317.19 Wh respectively. Actual driven-axle normal force, wheel slip, terrain, motor efficiency map, braking on slopes, temperature, voltage extremes, duty cycle and battery aging remain unverified.

## Motor rejection and shortlist
* Reject Pololu #4695 direct drive for this envelope: manufacturer states 100 rpm no load, extrapolated stall torque 39 kgf cm (~3.82 Nm), 3 A stall; manufacturer's 37D series continuous recommendation 10 kgf cm (~0.98 Nm). Neither meets required torque; stall is not a continuous rating. https://www.pololu.com/product/4695 and https://www.pololu.com/blog/867/new-products-24v-37d-metal-gearmotors
* Frankhu 4575-2460-PG series 24 V 100 W brushed planetary, manufacturer lists 50 rpm / 9 Nm rated point and 6.2 A motor rated current. Preliminary speed/torque shortlist only; obtain exact gearbox code, encoder, duty rating, loaded torque-speed and current curves, startup/stall current, shaft radial load, brake/holding capability, dimensions and quotation before approval. https://www.frankhumotor.com/24v-100w-45mm-planetary-geared-dc-brushed-motor-6-1600-rpm-30-n-m
* Cytron MDDS30 is a two-channel brushed driver, 7–35 V, 30 A continuous per channel per vendor. Not compatible with BLDC motors. Requires reviewed battery maximum voltage including regeneration, current limit, independent E-stop, stopping strategy and fault behavior. No wiring authorization.
* Jetson Orin Nano Super manufacturer 67 INT8 TOPS, 8 GB, 7–25 W mode range; system load is not necessarily module power. ROS Jazzy OS/JetPack/container and camera driver compatibility must be proven, not assumed.
* S2 30 m is a specific variant, range depends on reflectivity; confirm exact variant, enclosure and illumination limits. https://www.slamtec.com/en/s2/spec. D455 and D456 use USB; confirm outdoor performance and mounting geometry: https://www.realsenseai.com/products/450-series/ . NUCLEO-F446RE is a development board, not a safety controller.

## Budget
See [candidate BOM](bom_candidates_v1.csv) with date-stamped retailer observations and clearly labeled allowances. Totals EUR 1916.95 / 3205.72 / 4149.84 for economy/research/advanced, before contingency and shipping; mixed VAT basis not a quotation. Recommended research configuration is provisional pending budget and measured requirements; no procurement approval. No exact battery/motor order code until manufacturer review.

## Verification
Local Python executed the exact source Git blob 97836fa05b080c10684323be12fd3f74c6cc9cb2; 10 assertions passed after correcting an initial mistaken expected torque value in the test. This is an analytical/software check only. Physical gates G0–G10 remain unpassed.
