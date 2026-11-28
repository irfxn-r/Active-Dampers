# ADCU Slave and Daughter firmware

Bench firmware for the **current STM32F103C8** boards. The Slave accepts **damper click positions**, measures shaft angle using the AS5600 and drives its TMC2209. The Daughter reads its LSM6DSL and sends acceleration/gyro samples over the private damper CAN network. The Slave has a separate LSM6DSV driver. Both include a resident CAN bootloader and an external USB-CAN service tool.

**Built and desktop-tested; not flashed or verified on physical boards.** This is a bench release, not a validated suspension controller. In particular, an encoder detects lack of movement, not whether the obstruction is a true end stop or a stiff detent. Confirm calibration on the actual damper at an appropriate measured torque before installed operation.

## Build and files

From the repository root:

```powershell
python Firmware/build.py --test
```

Requires Python 3, ARM GNU `arm-none-eabi-gcc` on PATH and native `gcc` for the desktop tests. Reuses the existing, licensed CMSIS headers in `Daughter/daughter/Drivers/CMSIS`; no SDK download is needed. The old CubeMX Daughter scaffold is preserved and is **not** the firmware build entry point.

Outputs in `Firmware/build/` (not zipped):

- `slave-factory.bin`, `daughter-factory.bin`: initial SWD installation at **0x08000000**. Includes bootloader, application and image metadata. Does not contain the calibration page.
- `slave-app.bin`, `daughter-app.bin`, `manifest.json`: recurring CAN updates. Keep these together.
- Separate boot/application `.elf`, `.hex`, `.map` files for debugging. Application HEX alone does **not** install valid boot metadata; use the factory BIN for first installation.

The checked-in, unzipped handoff is `Firmware/releases/bench-v1/`, containing both factory BINs, both application BINs and their manifest. Refresh it with `python Firmware/build.py --test --release`. Its manifest records compiler, source digest and image hashes. These are bench images awaiting physical validation.

The Slave BOM uses C115962, an **8 MHz** crystal. The Daughter BOM uses C9002/X322512MSB4SI, a **12 MHz** crystal despite its generic schematic value. Default builds use those frequencies, PLL 72 MHz, APB1 36 MHz and CAN 250 kbit/s at 87.5% sample point. A failed HSE leaves the motor disabled. Confirm actual fitted crystal markings. `--hse` overrides both boards for a deliberate hardware variant; `--hse 0` uses HSI/PLL 64 MHz for bench diagnosis and is not the recommended CAN clock.

Flash allocation uses the C8's documented **64 KiB**, not an assumed extra flash bank:

- 0x08000000–0x08001FFF: 8 KiB resident bootloader.
- 0x08002000–0x0800F7FF: 54 KiB application.
- 0x0800F800–0x0800FBFF: 1 KiB image metadata.
- 0x0800FC00–0x0800FFFF: 1 KiB calibration/configuration.

Calibration uses STM32 internal flash as EEPROM-style storage, with version, board identity and CRC. It is written only after calibration/count confirmation, not on each movement. Loss of power while saving makes the record invalid and requires recalibration; this first implementation does not retain a second redundant calibration copy. Avoid a programmer's mass erase if preserving calibration. The factory image ends before the configuration page, but a mass-erase programmer setting still erases it.

## Node straps and connections

Three open/grounded jumpers select a corner; **closed = 1**, open = 0. All open is corner 0. Use 0 front-left, 1 front-right, 2 rear-left, 3 rear-right; 4–7 reserved. Configure each actual board's straps accordingly before connecting multiple boards. The firmware does not infer physical corner from wiring.

Slave: JP1/PB13 is bit 0, JP5/PB14 bit 1, JP6/PB15 bit 2; resulting nodes **0–7**. Daughter: JP4/PA3 bit 0, JP3/PA4 bit 1, JP2/PA5 bit 2; resulting nodes **8–15** (8 + corner). Duplicate IDs are not automatically resolved. Slave J4 and J5 are the same electrically parallel bus; there is no software forwarding between them.

Actual board maps are checked in `hardware-audit.json`. Refresh against the PCB with KiCad's Python:

```powershell
& 'C:/Program Files/KiCad/10.0/bin/python.exe' Firmware/tools/audit_hardware.py
```

No PCB/schematic modifications are made. Principal connections:

- Slave STEP PB1; DIR PA7; active-low EN PB11; driver standby PA6 held **low** for operation; TMC single-wire UART PA9, address 0, 115200 baud. AS5600 DIR PC14 low, I2C address 0x36. I2C PB6/PB7. CAN PB8/PB9 with remap, transceiver standby PA8 low. MS1/MS2 are grounded; external sense resistors are 0.1 ohm.
- The Slave UART net directly joins PA9 and PDN_UART, without a discrete pull-up/TX combining resistor. Firmware drives PA9 only for its request, releases it to input/pull-up before the reply, and waits for the driver's output-release interval before the next request. Confirm UART turnaround and rise time with a scope; failed readback prevents motor enable. R58 provides the driver's hardware EN pull-up during MCU reset.
- Daughter I2C PB6/PB7; IMU INT1 PB4 and INT2 PB5 are available, but this release reads data-ready over I2C. JTAG is disabled while retaining SWD. CAN PA11/PA12, transceiver standby PA10 low. **PA9 supplies the TCAN3413 VIO pin on this PCB revision**; firmware drives it high before leaving standby. Check its loaded voltage/current on the bench. It is not a shutdown input.
- Slave LSM6DSV interrupt nets do not reach the MCU on this revision; I2C data-ready polling is intentional. CAN reception is interrupt-driven with a bounded receive queue; application code does not poll the CAN hardware FIFO.
- USB is unused; the installed Slave enclosure can remain closed over it. SWD stays available for initial installation and recovery. No AS5600 or TMC OTP bits are programmed.

This is the **private ADCU bus**, not a decoder for the Lexus vehicle CAN buses. Terminate only the two physical ends; ensure common ground. The Master application/gateway must adopt this documented protocol; it is not implemented by this change.

## First calibration and damper clicks

Start with the mechanism accessible and the coupling checked. Establish a suitable current with the actual motor/adjuster before using automated stop finding. The service command requires an explicit current and maximum allowed shaft travel; no motion starts on boot. This bench build caps requested current at **300 mA RMS**; it does not claim this is a proven safe torque for an unknown damper. The limit is set through UART using the PCB's 0.1 ohm shunts, rounded down, with register readback and IFCNT checks before enable.

Install host dependencies once:

```powershell
python -m pip install -r Firmware/requirements.txt
```

Examples below use a serial CAN adapter on COM5, Slave node 0. Replace the backend/channel to match your adapter; the tool supports python-can backends such as SLCAN, PCAN and SocketCAN. No adapter is required to build or run desktop tests.

```powershell
python Firmware/tools/adcu.py --interface slcan --channel COM5 --node 0 status
python Firmware/tools/adcu.py --interface slcan --channel COM5 --node 0 eol --current-ma 100 --max-turns 2 --speed 200
```

The current and travel in this example are **illustrative, not validated damper settings**. `--reverse` exchanges which physical end becomes click zero. Select it so zero corresponds to the intended soft/hard end; firmware cannot identify damping direction. Speed is STEP pulses/sec at configured 16 microsteps, not RPM or clicks/sec; the actual motor step angle determines shaft speed.

EOL sequence:

1. Invalidate the previous saved calibration and disable the driver while configuring UART current.
2. Seek click-zero direction slowly. At least 800 ms into the leg, 600 ms without >8 encoder counts of movement identifies an end-stop candidate.
3. Reverse and measure unwrapped shaft travel to the opposite end-stop candidate.
4. Return to the first candidate and check agreement within 1% of measured travel plus 16 encoder counts. Save the measured range; keep normal click positioning locked.
5. Establish click spacing once, then save the number of **intervals** between the first and last click. For example, a knob with 21 stable positions has 20 intervals.

If the total click count is already known:

```powershell
python Firmware/tools/adcu.py --channel COM5 --node 0 clicks 20
```

If unknown, use guided teaching. The motor is disabled after EOL; manually turn the adjuster a known number of click intervals while the encoder measures travel:

```powershell
python Firmware/tools/adcu.py --channel COM5 --node 0 teach --known-clicks 5
```

The tool estimates total intervals from measured spacing and requests physical confirmation before saving. It rejects insufficient travel and estimates too far from a whole interval count. This assumes evenly spaced clicks and a rigid, slip-free coupling. A repeatable partial blockage can still look like an end stop: the operator must confirm both actual mechanical ends and the inferred count. Firmware does **not** claim to count unseen mechanical detents automatically.

After every power cycle or motion fault, explicitly reference the mechanism before positioning:

```powershell
python Firmware/tools/adcu.py --channel COM5 --node 0 home
python Firmware/tools/adcu.py --channel COM5 --node 0 move 5
python Firmware/tools/adcu.py --channel COM5 --node 0 stop
```

Saved travel/count/current remain across power cycles. `home` only seeks the known zero end; it does not repeat the full EOL measurement. This reference is necessary because the AS5600 is single-turn: storing the last commanded position cannot prove which turn the shaft occupies after power loss. Do not move the unpowered shaft while expecting the reference to remain valid. Re-run `eol` to replace calibration after mechanical changes. The tool sends a motion lease; Ctrl+C sends STOP. Loss of the lease stops motion within 2 seconds; loss of main-loop supervision cuts pulses within 100 ms. Maximum leg duration is 60 seconds and encoder/step travel is bounded.

Motion stops on missing/invalid magnet readings, implausible angle jumps, driver UART loss/reset/undervoltage/thermal/short warnings, CAN receive overflow/bus-off, no movement, travel limit or repeatability failure. A motion fault invalidates the live reference. No automatic retry into an obstruction is performed. Motor coils are disabled at rest; holding torque is not used to preserve a slipping mechanical assembly's reference.

## Daughter and Slave IMU data

The Daughter configures LSM6DSL at 104 Hz, +/-2 g, +/-250 dps. The Slave configures LSM6DSV at 120 Hz with the same ranges using its different register map. WHO_AM_I must match the correct sensor. Samples are raw signed little-endian XYZ: acceleration scale 0.061 mg/LSB, gyro 8.75 mdps/LSB. Orientation is the sensor's PCB axes, not vehicle axes; mounting transforms/bias calibration are not inferred.

Publication is capped at **50 sample pairs/sec per node**, reading the latest sensor output rather than every internal conversion. This leaves CAN capacity for all four Slaves, four Daughters, commands and updates. Each published sample uses paired gyro and acceleration CAN frames with a shared wrapping sequence number. Receivers must drop incomplete pairs and flag missing/stale frames. IMU data is sent without a control lease; status marks it healthy only while fresh. A failed IMU does not silently manufacture zero measurements. This release supplies samples and diagnostics, not a vehicle suspension control algorithm.

## CAN updates and recovery

First install the matching `*-factory.bin` over the fitted SWD header, with the enclosure open. For subsequent updates:

```powershell
python Firmware/tools/adcu.py --channel COM5 --node 0 update Firmware/build/slave-app.bin --target slave
python Firmware/tools/adcu.py --channel COM5 --node 8 update Firmware/build/daughter-app.bin --target daughter
```

The addressed application stops the motor, acknowledges and resets into its resident bootloader. Only the application and metadata pages are erased; calibration remains. Each data chunk is acknowledged, ordered and retryable. The bootloader checks target, flash bounds, vectors and full-image CRC, then writes the validity magic last. A corrupt or interrupted image is not launched. Repeat an interrupted update with the same command plus `--recovery`; the bootloader remains listening when no valid application exists. If an erase ACK is lost, restart the complete recovery update rather than attempting to resume an unknown transfer offset.

The boot request is passed through 16 bytes of reserved SRAM across software reset, with a magic/inverse check. It does not depend on backup-domain VBAT, which is not connected on the Daughter board. Both boot/application linkers reserve those same bytes.

The bootloader waits 750 ms before normal application launch. A service request keeps it resident; invalid images keep it resident indefinitely. Initial installation/SWD recovery remains necessary if the bootloader itself or its clock is damaged. There is no dual application slot, CAN bootloader self-update, cryptographic authentication or rollback guarantee. Use a trusted service bus. CRC detects accidental corruption, not malicious firmware.

## Validation boundary

`python Firmware/build.py --test` compiles both board applications and both bootloaders with warnings treated as errors and checks flash/RAM bounds. Desktop tests exercise actual C control/update logic with a simulated encoder and flash, including wraparound, travel learning, click mapping, timeout, sensor failure, sequence/retry handling, corrupt images, wrong board/vector rejection and power cuts throughout metadata commit. The hardware audit reads the actual current PCBs. The Python tests check update package validation.

Before installed use, bench-verify: current/torque and direction; true end-stop vs detent behaviour; encoder magnet/coupling and repeatability; clock/CAN timing and termination; Daughter GPIO-fed VIO; sensor orientation/data rates; motor temperature; CAN faults; SWD recovery; and actual power removal during erase/download/commit/calibration. Neither compilation nor simulated tests establish those physical behaviours.

## Primary references

- [ST STM32F103x8/xB datasheet](https://www.st.com/resource/en/datasheet/stm32f103c8.pdf), [RM0008 reference manual](https://www.st.com/resource/en/reference_manual/rm0008-stm32f101xx-stm32f102xx-stm32f103xx-stm32f105xx-and-stm32f107xx-advanced-armbased-32bit-mcus-stmicroelectronics.pdf).
- [TMC2209 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf): UART, external-shunt current regulation and standby polarity.
- [ST LSM6DSV register definitions](https://github.com/STMicroelectronics/lsm6dsv-pid), [ST LSM6DSL register definitions](https://github.com/STMicroelectronics/lsm6dsl-pid).
- [AS5600 manufacturer page](https://ams-osram.com/products/sensors/position-sensors/ams-as5600-position-sensor), [TI TCAN3413](https://www.ti.com/product/TCAN3413).
- BOM crystal verification: [Slave C115962](https://jlcpcb.com/partdetail/Yxc-X50328MSB2GI/C115962), [Daughter C9002](https://www.lcsc.com/product-detail/C9002.html).
