Push-Location $PSScriptRoot
try {
 arm-none-eabi-gcc -mcpu=cortex-m0plus -mthumb -Os -Wall -Wextra -Werror -ffreestanding -nostdlib -T flash.ld libra.c -lgcc -o libra.elf
 if ($LASTEXITCODE -ne 0){throw "Compilation failed"}
 arm-none-eabi-size libra.elf
 arm-none-eabi-objcopy -O ihex libra.elf libra.hex
 arm-none-eabi-objcopy -O binary libra.elf libra.bin
} finally {Pop-Location}
