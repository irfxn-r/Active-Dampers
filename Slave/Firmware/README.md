# Slave firmware

The implementation is now in [`../../Firmware`](../../Firmware/README.md): Slave click control/EOL calibration, Daughter IMU telemetry, shared CAN protocol, resident bootloaders, updater, builds and desktop tests. The section below preserves the original service requirements. Hardware validation remains outstanding; see the main firmware README for exact limits and bench procedure.

The installed Slave enclosure now has a continuous wall over USB. The USB connector stays on the PCB for bench access with the lid removed. Normal installed firmware updates are intended to use the private damper CAN network.

## Current implementation status

The Slave is STM32F103C8T6. Its factory system-memory bootloader does not provide CAN programming, so the implementation uses a custom flash-resident CAN bootloader. Initial installation and recovery use the existing SWD header with the enclosure open. Keep SWD available; do not seal or pot its contacts. Firmware builds and desktop tests do not replace a hardware update/recovery test.

## Required update behaviour

- Install the resident bootloader once over SWD before final assembly. Reserve its flash region and a separate image-validity/metadata area in the application's linker layout; choose sizes after building the actual firmware, within the C8's documented capacity.
- Update one addressed Slave at a time over the private damper CAN bus, using a Master gateway or a USB-CAN service adapter. Finalise node identification, arbitration IDs and bitrate together with the application protocol.
- Disable the motor driver and STEP output before accepting an update, and keep the driver disabled in bootloader/recovery mode.
- Validate image target, bounds and transfer sequence. Erase/write only the application region, verify the complete image, and commit image validity last. Interrupted or corrupt downloads must remain recoverable over CAN rather than jumping into a partial application.
- Preserve device identity and calibration settings outside the erased application region. Configure boot-region protection only after recovery and updating have been tested.
- Validate power interruption, corrupt/missing frames, wrong target selection, watchdog resets and reflash recovery on real hardware before relying on the sealed deployment.

ST reference: https://www.st.com/resource/en/application_note/an2606-introduction-to-system-memory-boot-mode-stmicroelectronics.pdf

A closed USB opening removes that ingress path; printed walls, lid gasket, glued identifier, potted leads and the motor interface still require physical sealing validation. No ingress-protection rating is claimed.
