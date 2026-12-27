# The CP/M from the Yamaha ROM, on a floppy

The Yamaha YIS-503IIIR has CP/M 2.2 in an internal ROM ("MSX-2 CP/M V2.2, NET-SHELL Version", 1987.10/29). If you have this ROM,
you can put its CP/M on a 720 KB diskette that starts on other MSX2 computers too. This was our first CP/M disk; how it led to a
version without the ROM is told in the [main README](../README.md#how-this-came-about).

**There is no Yamaha code here**, neither the ROM nor a finished disk. The scripts take it from your ROM. Keep the result for yourself.
If you only want CP/M on your MSX, take the [free disk](../README.md#using-it): it does more and needs none of this.

## 1. Save the ROM

On the YIS-503IIIR you need a disk drive or an SD card interface with MSX-DOS, and 96 KB free. Copy `ROMS503.COM` to it and type

    ROMS503

It only reads memory and writes six files of 16 KB. `503CPM.ROM` is the one needed here. The others are the BIOS, BASIC and sub ROM and
the two halves of the network module (without the module they have no useful contents). Copy `503CPM.ROM` to a modern computer.

It is the right one if its SHA-1 is `f4f7a54cdf5a9dd6c59f7cb219c2c5eb0a00fa8a`, the same as in openMSX's description of this computer.
We know only this version. `build.py` checks the part it uses and refuses any other.

## 2. Make the disk

You need Python 3 and this whole repository, nothing else:

    python3 yamaha/build.py 503CPM.ROM cpm22-yamaha.dsk

The ROM may also be a part of a larger file. The disk gets the programs of the ROM, our `COPY`, and the free programs from
`tools/` and `langs/`. To choose your own, name them:

    python3 yamaha/build.py 503CPM.ROM cpm22-yamaha.dsk TURBO.COM TURBO.MSG tools/PIP.COM

## 3. Write it to a diskette

As the free disk: see [Using it](../README.md#using-it), with the other file name. **This erases the diskette.** Put it in drive A:
and switch the MSX on. It must stay there, because CP/M reads a part of itself again after every program.

## Using it

| | |
|---|---|
| A: | the floppy drive, 720 KB |
| B: | the second floppy drive, 720 KB |
| C: to F: | hard disk partitions |
| G: | the first floppy drive for 360 KB diskettes; asks to change the disk. Never write to G: with a 720 KB diskette in: files would be damaged |
| H: | RAM disk, from 128 KB of memory; at most 508 KB |

- It is for MSX2 and later with 64 KB of RAM. For MSX1 take the free disk.
- Never use it with an SD card or hard disk interface as drive A:. It would treat the card as a CP/M diskette.
- `NUTL` and `NPIP` are for the class network and do nothing without it. `BASIC` restarts the computer; with the disk in the drive,
  CP/M starts again.

## How it works

**The ROM** holds CCP, BDOS and BIOS as one block, from 0200h to 298Fh, that runs at C400h. The programs are in the rest. Their list
begins at the end of the ROM and goes down, 16 bytes each: name, address, number of 128-byte records.

**The disk** has our boot sector, that block in sectors 1 to 20, and the files from sector 36. The ROM's BIOS already calls the MSX
disk ROM through the hook at FFA7h, so it needs no driver.

**One repair.** The routine at E8D2h that prepares the RAM disk stops the start on computers with 64 KB, never ends with 4 MB,
and makes H: too large with more than 576 KB. `build.py` puts `RAMFIX` in its place. The story of this bug is in the main README.

| File | |
|---|---|
| `ROMS503.COM`, [`ROMS503.MAC`](ROMS503.MAC) | saves the ROMs, under MSX-DOS 1 or 2 |
| [`build.py`](build.py) | finds CP/M in the ROM file, repairs it and makes the disk |
| [`../cpmdisk.py`](../cpmdisk.py) | the disk format, used for the free disk too |
| `RAMFIX.BIN`, [`RAMFIX.MAC`](RAMFIX.MAC) | the repair |
| `BOOT.BIN`, [`../BOOT.MAC`](../BOOT.MAC) | the boot sector |
| `COPY.COM`, [`../COPY.MAC`](../COPY.MAC) | copies files |
| [`parts.py`](parts.py) | makes the four ready parts from their sources; only this needs Microsoft's M80 |

All of these are our own. The sources are for M80.

## Tested

`ROMS503` on a real YIS-503IIIR. A disk with the same system on a real Sanyo MSX2+, without and with a memory mapper. The disk that `build.py`
makes now, with the programs above, in openMSX only: MSX2 and MSX2+ computers with 64 KB to 4 MB.
