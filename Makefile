# Rebuild hook.bin.  Any GNU toolchain for 32-bit big-endian PowerPC ELF will do.
CROSS?=		powerpc--netbsd-
CFLAGS=		-O2 -Wall -Wextra -Werror -ffreestanding -fno-builtin \
		-mcpu=970 -m32 -mno-altivec -msoft-float -fno-pic \
		-fno-jump-tables -fno-stack-protector \
		-fno-tree-loop-distribute-patterns \
		-fno-asynchronous-unwind-tables

# Where the driver's own routines sit when its container is at 0x3c7f4000.
DRIVER=		--defsym=d_rd=0x3c804e70 --defsym=d_wr=0x3c804dc8 \
		--defsym=d_ddcset=0x3c8024ec --defsym=d_hpd=0x3c7fffec

hook.bin: hpd.c thunk.S
	$(CROSS)gcc $(CFLAGS) -c hpd.c -o hpd.o
	$(CROSS)gcc -c thunk.S -o thunk.o
	$(CROSS)ld -N -Ttext=0x3c80b518 -e h_ddc $(DRIVER) -o hook.elf hpd.o thunk.o
	$(CROSS)objcopy -O binary -j .text hook.elf hook.bin
	$(CROSS)nm hook.elf | grep ' h_'

clean:
	rm -f hpd.o thunk.o hook.elf
