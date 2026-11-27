# Slave value and JLCPCB corrections — 16 November 2026

Updated the two schematic files, PCB properties, `jlcpcb/project.db` and assembly BOM. Existing placements, pads, tracks, vias, zones, connectivity and assembly exclusions were preserved. Original files are in `before-value-corrections.zip`.

## Limited value changes

- C30: PCB 22 nF -> 100 nF to match the schematic and TMC2209 charge-pump requirement.
- C23, C32–C35: 22 nF -> 100 nF, 50 V X7R supply bypass capacitors.
- R52/R55: now 51 ohm Basic C23197 and 68 ohm Promotional Extended C27592, replacing the previously selected 60.4-ohm Extended pair. Both are 0603, 1%, 100 mW and fit the existing pads. With JP4 closed, total termination is 119 ohms (117.81–120.19 ohms at 1% worst case), within the 100–130 ohm CAN termination range. There is no grounded midpoint capacitor in this circuit, so equal values are not required. Pads, placements and routing are unchanged.
- R8/R9: 69.8k/22.1k -> 75k/24k using Basic 0603 parts. With the 0.8 V feedback reference, nominal output is 0.8*(1+75/24) = 3.300 V; previous nominal output was approximately 3.327 V.

## Purchasing data

Corrected value/package mismatches, conflicting manufacturer part numbers, the 0.1 ohm 2010 sense-resistor assignments (now 1 W, 1%, C840607), and missing IC assignments. All 51 mapped references are synchronized between schematic, PCB and the plugin database. The BOM was regenerated while preserving existing exclusions.

The 30 distinct selected catalogue parts now comprise **20 Basic, 3 Promotional Extended and 7 ordinary Extended** entries. Promotional status was verified on 16 November 2026 using the official parts-library website's listing data (`preferredComponentFlag`), rather than the older individual-part response which omitted that field. The website's listing code uses that flag to display the Promotional Extended tooltip. Full results and source links are saved in `jlc-website-classifications.json`; the repeatable check is `check_website_classifications.py`.

Confirmed Promotional Extended:

- U1: STM32F103C8T6, C8734.
- D5: B5819WS, C64886.
- R55: 68-ohm 0603 resistor, C27592.

Ordinary Extended selections: R4/R5 C840607; IC1 C41707191; IC2 C79815; IC3 C22445415; U5 C2150710; U7 C126672; J6 C165948. A complete search of all 1,586 current Basic/Promotional catalogue entries found no compatible replacements for these seven part types while preserving the existing PCB pads and pinout. The available CAN alternatives use SOIC/SOP-8; the available IMU is MPU-6050 in QFN-24; the listed buck converters use other packages; no matching AS5600, QFN-28 stepper driver, USB-C connector or 2010 0.1-ohm resistor was present. Search evidence: `basic-promo-catalogue.json` and `dropin-search-results.json`. Backup before the termination substitution: `before-can-termination-substitution.zip`.

JLCPCB states that Basic and Promotional Extended parts qualify for $0 feeder loading fees in Economic PCBA: https://jlcpcb.com/parts/basic_parts . This does not waive the component price or other assembly charges. Stock is a snapshot, not a reservation. Basic feedback resistors avoid two otherwise Extended selections.

Still unassigned: J3 (Samtec SHF-105-01-F-D-TH) and L2 (22 uH, existing Taiyo-Yuden MD-4040 footprint). A generic 4x4 mm inductor was not assigned without verifying land pattern and saturation current. AS5600-ASOM C79815 reported only 2 in stock.

## Checks and remaining issues

KiCad 10 successfully parsed the edited files. Before/after netlists have identical connectivity. Comparing the PCB against the saved original confirms only properties changed. Every assigned resistor/capacitor package matches its footprint size, and the SQLite database integrity check passed.

ERC from the preceding value review: 16 findings (4 errors, 12 warnings). The termination update preserves the netlist exactly. Re-running DRC after that update gives the identical 63 findings, zero unconnected items. Existing findings were not suppressed. This is not a fabrication-ready sign-off.

The main functional issue outside this value-only edit is U5 DIAG and INDEX outputs connected together and to GND. These need a wiring/PCB correction before powering the board. Existing clearance, drill-size, overlapping-zone and other DRC issues also remain. J1 exists in the schematic but not the PCB; J3 is the placed debug header. Existing gerber/CPL files were not regenerated.

Sources: [TMC2209 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf), [TI LMR51610-Q1](https://www.ti.com/product/LMR51610-Q1), and live JLCPCB component detail responses at `https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=...`.

DIAG is U5 pin 11, a diagnostic output driven high for driver errors or enabled StallGuard stall detection. INDEX is pin 12, an output showing the internal microstep sequence zero point, normally once per four full steps. It is not a measured shaft-position encoder. If unused, leave these outputs separately unconnected; do not ground them. They remain grounded in the current design because this sourcing task does not authorize PCB rerouting. Reference: TMC2209 datasheet sections 1.8, 2 and 15.4.

CAN termination reference: https://www.analog.com/en/resources/app-notes/an-1123.html . The 119-ohm substitution has not been validated on hardware or a vehicle CAN network.

## Latest user-edit review and notation correction

The latest saved schematic connects U5 DIAG to U1 PB10 and INDEX to PB2; the corresponding output/output ERC error is gone. Previous statements above that these pins remain grounded are superseded by this check. Current ERC has 15 findings: 3 power-driver annotation errors and 12 warnings. DRC has 63 findings, no unconnected items, and one footprint identifier parity warning for IC1 (missing SamacSys_Parts: prefix in the schematic).

C41 is now written as 100nF throughout schematic, PCB, project.db and BOM. 0.1uF was electrically equivalent but triggered the plugin's literal-string plausibility check. There are no remaining same-LCSC/different-value groups in project.db. The open editors had retained the older notation and saved it back once during this review; reload the PCB and schematic from disk before saving or regenerating with the already-open editor. Live editor changes could not be completed through the UI controls, so only the saved files and database are verified corrected.

Confirmed power-supply gap: IC1 VIN/EN net after D2 has no directly connected input bypass capacitor. C23 and C32–C35 are on +12V before the diode, C41 is bootstrap and C42 is output. TI recommends 2.2uF or more of high-frequency input decoupling between VIN and GND, locally at the regulator (LMR51610-Q1 section 8.2.2.6). Addressing the net and placement requires a deliberate schematic/PCB correction, not a value-only substitution; it was not changed here.

Other review limits: L2 and the manually assembled C21 still need exact ratings/part selection; C21 is excluded from assembly BOM. USB through D5 must not be assumed to supply the motor adequately. PA9 single-wire UART requires suitable half-duplex firmware and line drive/release; this Slave folder contains no firmware to verify that. IMU INT1/INT2 are not connected to the MCU (polling remains possible). No manufacturing or vehicle qualification is implied by this source review.

## U7 replacement — LSM6DSVQTR

At the user's request, U7 now selects ST LSM6DSVQTR, JLCPCB C17496470, replacing LSM6DSLTR C126672. Updated the schematic symbol and fields, PCB part/pin metadata, project.db and assembly BOM. The existing LGA-14 3x2.5mm 0.5mm-pitch footprint, placement, pads, routes and physical connectivity are preserved. The project-local Slave_Devices.kicad_sym and sym-lib-table contain the replacement symbol, including OCS_Aux and SDO_Aux on pins 10/11 with explicit no-connect flags. Existing I2C-mode wiring is compatible with the LSM6DSV family connection table.

JLCPCB explicitly lists Economic and Standard PCBA eligibility: https://jlcpcb.com/partdetail/STMicroelectronics-LSM6DSVQTR/C17496470 . This is ordinary Extended, not Basic or promotional Extended. Eligibility does not imply a waived feeder fee. Live checks reported 12,454 in stock; stock is not reserved. Evidence: lsm6dsvqtr-current.json and lsm6dsvqtr-assembly.json.

Validation used ST's LSM6DSV family datasheet: https://www.st.com/resource/en/datasheet/lsm6dsv.pdf (pin table and LGA-14 mechanical drawing). The exact QTR order code is not present in that public family PDF, and JLCPCB leaves its package field blank; Arrow's exact-QTR listing independently states 14-pin LGA, 2.5x3mm, 0.86mm maximum height. Thus the family-level pin/package comparison is documented; it is not a hardware test of the QTR variant.

Firmware must use an LSM6DSV-compatible driver: the register map, identity and initialization differ from LSM6DSL. No Slave firmware was modified or validated. Before/after netlists have identical physical pin connectivity; PCB geometry is identical. ERC remains 15 findings; DRC remains the identical 63 findings, with zero unrouted items and zero schematic parity findings. Backups are in before-imu-swap-*.zip. Reload both editors from disk before saving to prevent an open older copy restoring the old IMU fields.

## L2 assigned — DDY SFEK4020A-220M-HF

L2 now selects C22464397 in input.kicad_sch, PCB fields, JLCPCB Tools project.db and BOM. 22uH, 4.0x4.0mm body, 2mm maximum height. Datasheet saturation-current figures are 2.1A and 2.5A (lower/typical); thermal-current figures 1.2A and 1.5A (lower/typical), DCR 0.600 ohm maximum. Manufacturer specifies these figures at 20C; application temperature still requires verification. It is ordinary Extended, eligible for Economic and Standard PCBA, not promotional. Stock snapshot: 2,004.

The manufacturer bottom-terminal drawing was compared to the actual saved PCB pads. Existing pads are 1.2x3.7mm at +/-1.4mm, with 1.6mm gap. Recommended lands are 1.2x3.5mm, with 1.8mm gap (centres +/-1.5mm). The selected part's nominal terminals overlap the existing lands, but this is not an exact recommended-pattern match: pads sit 0.1mm inward per side and are 0.2mm longer. Existing footprint, placement, copper and routing were preserved as requested. Verify solder-joint coverage during assembly inspection; no solderability or hardware test was performed.

Manufacturer series drawing and electrical table: DDY-inductor-datasheet.pdf pages 3/4 (the series document includes the exact 22uH part). Selected part data: l2-selected.json. JLC listing: https://jlcpcb.com/partdetail/DDY-SFEK4020A_220MHF/C22464397 . Manufacturer's 25V DC component voltage limit means this assignment is for the present nominal 12V input design; it is not approval to use the regulator's full 65V input rating. Backup before assignment: before-l2-assignment-*.zip. BOM grouping, DB integrity and unchanged physical PCB content were verified.
