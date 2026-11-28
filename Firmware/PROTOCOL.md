# ADCU private CAN protocol v1

Classic CAN, standard 11-bit IDs, 250 kbit/s. All packets are exactly 8 bytes, little endian unless stated. No broadcast motion/update commands. Node 0–7 Slave, 8–15 Daughter; corner straps select low three bits. This protocol is new and requires matching Master/gateway support.

## Application commands

Request ID **0x600 + node**, reply **0x620 + node**. Byte 0 opcode, byte 1 transaction number (increment for each new command), bytes 2–7 arguments, unused bytes zero. Exact duplicate of the last packet repeats its reply without repeating the action. Only retry the same packet immediately after an ACK timeout; do not reuse a transaction intentionally.

- 0: status request, no arguments.
- 1: renew motion lease, no arguments; send every 250–500 ms during EOL/home/move. Timeout 2000 ms.
- 2: stop, no arguments. Does not clear a fault or restore a lost reference.
- 3: EOL calibration: bytes 2–3 requested RMS current mA (50–300), byte 4 maximum shaft turns (1–16), bytes 5–6 STEP pulses/sec (100–800), byte 7 reverse DIR (0/1). Requires healthy encoder, motor idle and UART configuration readback. Erases old calibration first.
- 4: reference/home, no arguments. Uses saved current/travel/direction. Requires saved range and healthy encoder.
- 5: save click count: bytes 2–3 total click intervals (1–200). Requires learned range and reference. ACK success follows flash save/verification. Minimum 16 encoder counts per click.
- 6: set position: bytes 2–3 target click (0–saved maximum), requires reference and configured click count. Can retarget a movement; starts/renews lease.
- 0x7F: enter bootloader: bytes 2–5 ASCII `BOOT`. Motor disabled, ACK then software reset. Supported on both boards.

Reply: byte 0 echoed opcode, byte 1 transaction, byte 2 result (0 accepted, 1 malformed packet, 2 invalid state/arguments/action failure), byte 3 current state, bytes 4–7 signed learned span. Inspect periodic status for the specific fault. Non-Slave motion commands are rejected.

State codes: 0 uncalibrated, 1 needs home, 2 idle, 3 moving, 4 seek zero, 5 seek maximum, 6 verify zero, 7 range learned/count needed, 8 fault.

Fault codes: 0 none, 1 bad command, 2 bad state, 3 sensor invalid, 4 driver fault, 5 lease expired, 6 travel/time limit, 7 insufficient movement, 8 endpoint repeatability mismatch, 9 tracking failure, 10 storage failure, 11 CAN overflow/bus-off. Some request failures only appear as a negative ACK, without changing the controller's current fault state.

## Telemetry

- **0x400 + node**, 10 Hz status: [protocol=1, board(1 Slave/2 Daughter), state, fault, maximum_click, requested_click, flags, firmware_version=1]. Flags bit 0 referenced, bit 1 driver configured, bit 2 IMU fresh. Requested click is the last target, not measured position.
- **0x420 + node**, 10 Hz: signed int32 learned span, signed int32 unwrapped encoder position relative to session zero. Both in 4096-count/revolution units. Position is not meaningful before reference. A negative span is valid and reflects encoder orientation.
- **0x440 + node**, gyro sample: [sequence, publication Hz=50, gx int16, gy int16, gz int16].
- **0x460 + node**, acceleration: [same sequence, publication Hz=50, ax int16, ay int16, az int16]. Scale: 8.75 mdps/LSB and 0.061 mg/LSB. Pair by sequence and node; discard incomplete/stale samples. Sequences wrap at 256. Sensor conversion rates are 104/120 Hz; publication reads the latest output at up to 50 Hz without a FIFO.

Telemetry has no hardware timestamp and may be dropped under bus load. Receivers should timestamp on receipt and monitor sequence gaps. Each node occupies approximately 100 sensor frames/sec plus 20 status frames/sec. At a conservative 135 bits/frame, eight nodes use about 130 kbit/s before commands/ACKs. Configure the entire bus load before increasing sample rates or adding other traffic. Motor calibration/service updates should be performed stationary on the bench.

## Resident bootloader

Request **0x700 + node**, reply **0x710 + node**. All 8 bytes. Replies: byte 0 echoed opcode, byte 1 result (0 OK, 1 malformed/target/bounds, 2 wrong order/state, 3 flash failure, 4 image/vector/CRC failure), bytes 2–3 next expected data sequence uint16, bytes 4–7 accepted byte offset uint32.

- 0 probe: remaining bytes zero; holds bootloader resident.
- 1 begin: byte 1 board (1/2), byte 2 format=1, byte 3 zero, bytes 4–7 application length (even, 256–55296). Stages transfer without erase.
- 2 prepare: bytes 4–7 expected image CRC32; other argument bytes zero. Requires begin. Invalidates metadata, erases only required application pages. Wait up to 10 seconds for ACK. If ACK lost, restart from begin; do not resend prepare into an unknown state.
- 3 data: bytes 1–2 uint16 sequence starting at zero; bytes 3–6 four firmware bytes; byte 7 zero. Last chunk may contain two bytes plus 0xFF padding. ACK after programming/readback. Retry same sequence/content on timeout; duplicate immediately preceding chunk is idempotent. Other out-of-order chunks are rejected.
- 4 commit: remaining bytes zero. Requires all bytes. Verifies board, flash boundaries, aligned SRAM stack vector, Thumb reset vector inside image, and full-image CRC32. Commits metadata body then magic last. Duplicate successful commit is idempotent.
- 5 run: remaining bytes zero. Allowed only outside an active transfer and when committed image validates. Jumps to application; no ACK. Check application status after launch.

Boot beacon **0x730 + node**, every 500 ms: [0x42, board, protocol=1, transfer_state, offset uint32]. Transfer state 0 idle, 1 begin staged, 2 receiving, 3 committed. No valid image means remain resident. A reset after interrupted transfer restarts from begin; partial offsets are not resumed across reset.

CRC is reflected IEEE CRC32, polynomial 0xEDB88320, initial/final XOR 0xFFFFFFFF (Python `zlib.crc32`). Metadata layout six uint32: magic 0x41444932, board, image length, image CRC, image format version=1, CRC of first 20 metadata bytes. Calibration is a separate CRC-protected record at 0x0800FC00 and is never in the CAN application's erase range.
