ENTRY(Reset_Handler)
/* Generated --defsym FLASH_ORIGIN/FLASH_LENGTH selects boot or application. */
MEMORY {
 FLASH (rx) : ORIGIN = FLASH_ORIGIN, LENGTH = FLASH_LENGTH
 RAM (rwx) : ORIGIN = 0x20000010, LENGTH = 20K - 16
}
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
 .vectors : { KEEP(*(.vectors)) } > FLASH
 .text : { *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH
 .ARM.exidx : { *(.ARM.exidx*) } > FLASH
 _sidata = LOADADDR(.data);
 .data : { . = ALIGN(4); _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT> FLASH
 .bss (NOLOAD) : { . = ALIGN(4); _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
 ASSERT(_ebss < _estack - 2048, "Less than 2 KiB stack remains")
 /DISCARD/ : { *(.comment*) *(.note*) }
}
