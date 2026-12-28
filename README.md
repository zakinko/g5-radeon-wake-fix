# Power Mac G5 white screen after sleep: ATI Radeon 9600 XT driver fix for Mac OS X 10.5 Leopard

[日本語](README.ja.md)

On a Power Mac G5 with Apple's Radeon 9600 XT, running Mac OS X 10.5.8, the
display side of the system stopped working after the first wake from sleep.
`system_profiler SPDisplaysDataType` never returned, and the next sleep took
45 seconds and came back to a white screen. It happened every time.

This is a small patch to the card's driver, `ATY,Whelk` 1.0.1f87, that fixes it.

## Symptoms

- White or blank screen after waking a Power Mac G5 from sleep
- The first wake looks fine, then the display freezes or the next sleep fails
- WindowServer stuck in uninterruptible wait (state `U` in `ps`)
- System Profiler hangs on Graphics/Displays
- `kextstat` lists `com.apple.driver.ndrv.ATY,Whelk` 1.0.1f87

The card shows up as `ATY,RV360`, device ID 0x4152, in System Profiler.

## What goes wrong

The driver reads the monitor's EDID by toggling the DDC lines itself. On this
card that also disturbs the hot plug sense line, and the hot plug interrupt
fires although nothing was plugged or unplugged. The driver believes it and
probes all connectors again, over DDC, which fires the interrupt again. An empty
connector takes over a second to give up, so one round takes about 22 seconds,
and it never ends.

Each output has its own instance of the driver, and one output's DDC traffic
sets off the other's interrupt. Mac OS X reading the EDID at login is enough to
leave one such false event pending. It is acted on at the next wake, which is
why the first sleep always did it.

I do not know whether the lines disturb each other on the board or in the chip.

## What the patch does

It notes the time whenever DDC is driven, and ignores hot plug interrupts that
arrive in the next one to two seconds. The time is kept in a spare scratch
register on the card (`BIOS_7_SCRATCH`), where both instances can see it. The
source is `hpd.c`.

The card's ROM is not touched, and neither are Apple's files. The patched driver
is an extra bundle with a higher version number, which Mac OS X then prefers.

## Installing

### [Download the ZIP](https://github.com/zakinko/g5-radeon-wake-fix/releases/latest/download/g5-radeon-wake-fix.zip)

1. Download it on another computer. Leopard's own software is too old to connect
   to GitHub.
2. Copy the ZIP to the G5, on a USB stick for example, and double-click it there.
3. In System Preferences, Sharing, turn on Remote Login. If the screen should
   stay dark, you can then still get in and remove the patch.
4. Double-click `Install.command` and type your password when asked. Nothing
   shows while you type it.
5. Restart.

To go back to Apple's driver, double-click `Uninstall.command` and restart.

The same from Terminal or over ssh, in the unpacked folder:

    sh install.sh           # install
    sh install.sh remove    # go back to Apple's driver
    sudo shutdown -r now    # restart, after either

To check, `kextstat | grep ndrv` shows `ATY,Whelk` 1.0.1f92 once it is in use.

No Apple code is included here. The patched driver is made from the one on your
own 10.5.8 system, and nothing is installed if that is not the exact file the
script knows.

`hook.bin` is built from `hpd.c` and `thunk.S`; `make` rebuilds it with a
PowerPC ELF cross toolchain.

## Tested

One machine: Radeon 9600 XT 128MB (109-A13601-00, ROM 113-A13602-121), one Apple
Cinema Display at 1680x1050, Mac OS X 10.5.8 (9L31a). Three short sleeps in a row
left the display system responding, checked over ssh, and the picture was seen to
come back after one more. Longer sleeps have not been tried. Plugging a monitor in or out while the machine is
running has not been tried, nor has any other card.

## License

BSD 2-clause, for the files in this repository. The driver itself is Apple's.
