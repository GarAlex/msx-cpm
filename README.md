# CP/M 2.2 for MSX, on a floppy

Version 0.5, 2026-12-25. A CP/M 2.2 system disk for MSX computers with a 3.5 inch drive. It needs no special ROM.

- CCP and BDOS: the original Digital Research source, free to use since 2022 (`dri/LICENSE.txt`).
- BIOS, boot sector, `COPY` and `NEWDISK`: our own code. We studied how the CP/M in a Yamaha ROM works (see below) and kept its disk
  layout, so the diskettes are compatible, but none of its code is used.

## Using it

You need an MSX with 64 KB of RAM and a 720 KB or 360 KB drive. With a memory mapper of 128 KB or more there is also a RAM disk, H:.

On an MSX1 the screen has 37 columns and most CP/M programs expect 80, so their screens can look bad. DIR writes two names in a line
there. After most programs an MSX1 loads a part of CP/M from the diskette again, as the first CP/M computers did: leave the CP/M
diskette in A:, or CP/M asks for it. An MSX2 keeps that part in the video memory.

Write `cpm22-free.dsk` to a 720 KB diskette, or `cpm22-360.dsk` (the same files) to a one-sided 360 KB diskette. **This erases the diskette.** Look up the drive's name first, because the same
command would erase any other disk too.

- macOS: `diskutil list external`, then for example `diskutil unmountDisk disk4` and
  `sudo dd if=cpm22-free.dsk of=/dev/rdisk4 bs=9216`. If macOS then says that the disk is not readable, choose Ignore.
- Linux: `lsblk`, then `sudo dd if=cpm22-free.dsk of=/dev/sdX bs=9216`
- Windows: any program that writes raw 720 KB floppy images.

Put it in drive A: and switch the MSX on. Some first commands:

    DIR           STAT              PIP H:=A:*.*[V]
    ASM HI        CC HELLO          DDT HI.COM
    LOAD HI       CLINK HELLO       F83
    HI            HELLO             BBCBASIC, end with *BYE

Drives:

| | |
|---|---|
| A: | the floppy drive, 720 KB or 360 KB, recognized by itself; the CP/M disk belongs here |
| B: | the second drive. With one drive, CP/M asks for the other disk: `Insert diskette for drive B:` `and press RETURN`. Other keys do nothing |
| H: | RAM disk, with a memory mapper |

`COPY *.* B:` reads as many files as fit into the memory, then writes them, so with one drive it needs few changes of the disk
(PIP needs more).

A disk for B: must be prepared once:

    NEWDISK       erases the disk in B: and makes it an empty CP/M disk
    NEWDISK S     the same with the system of A:, so that it can be started
    NEWDISK F     formats it first, for a new disk. NEWDISK FS does all of it

F uses the formatting routine of the MSX disk ROM, which may ask a question of its own: two sides, 80 tracks give 720 KB, one side gives 360 KB. The
other two commands keep the size that the disk has.

`NEWDISK FS` and `COPY *.* B:` make a complete copy of this disk. **CP/M does not notice DOS files on a 720 KB or 360 KB disk and would write
over them.** DOS disks of other sizes, such as a partition of a hard disk or an SD card, are refused with "Select".
With one drive stay on A: and use B: for copying: on B: every command asks for A: first.

It is a CP/M disk: MSX-DOS and modern computers cannot read its files. In openMSX, use the image as drive A.

## How this came about

This started with a question: was CP/M 2.2 ever available for MSX? Almost everybody used MSX-DOS, which understands CP/M
programs, so few people asked. There was a CP/M 3 disk from RVS Datentechnik in Germany (1987), but no 2.2 disk could be found.

**It was in a ROM.** The Yamaha YIS-503IIIR, the MSX2 used in Soviet school classes, has "MSX-2 CP/M V2.2, NET-SHELL Version"
of 29 October 1987 in an internal ROM, started with `CALL CPM`. The pupils' computers had no disk drive: programs came over the
class network and were kept in a RAM disk, drive H:. We saved the ROMs of a real one with a small program,
[`ROMS503`](yamaha/ROMS503.MAC), from an SD card.

**It could already read floppies.** The BIOS in that ROM calls the MSX disk ROM through the documented hook at FFA7h. So a
bootable disk needed only a small [boot sector](BOOT.MAC) that loads the same code at the same address. It worked in the emulator.

**Then a real Sanyo stopped at a blue screen.** Only the function key line was there. In the emulator the same machine worked
with 128 KB and stopped with 64 KB. Yamaha's BIOS knows that a 64 KB computer cannot have the RAM disk and removes it from its
drive table, but it clears the wrong entry: G: (the floppy drive in 360 KB format) instead of H:. Then it formats a RAM disk that
does not exist, on top of itself. The YIS-503IIIR has 128 KB, so nobody noticed. The same routine never ended with 4 MB.

**With [that routine repaired](yamaha/RAMFIX.MAC) it worked** on the Sanyo, also with a memory mapper, with Turbo Pascal running from the RAM disk.

**But it could not be shared.** The disk contained Yamaha's code, and few people have that computer. If you do, you can make the
same disk from your own ROM: **[how to do it, with all scripts and sources](yamaha/README.md)**. For everybody else: CP/M itself may
be distributed freely. Only the BIOS was missing: the part every computer maker had to write. So we wrote one for MSX.

**First for MSX2 only.** The ROM came from an MSX2, and so did the computers we tested on. An MSX2 also has what CP/M likes: 80
columns, and enough video memory to keep a copy of CCP and BDOS, so the diskette is not needed after every program.

**Then for MSX1 too.** Little was missing. Without that video memory, CP/M reloads from the diskette, as it did on the first CP/M
computers, and now it checks what it loads: with another diskette in the drive it would have started garbage. DIR had to fit into
a narrow screen. The surprise was the memory mapper. An MSX2 sets it up when it starts, an MSX1 does not: all four pages showed the
same memory, and the disk ROM overwrote our boot sector before it could run. But the disk ROM calls the boot sector once before
that, and there we set up the mapper.

## What is different from the ROM version

Tested in openMSX and on a real MSX. MSX1 and 360 KB disks are tested in openMSX only.

| | ROM version | this one |
|---|---|---|
| RAM disk H: | at most 36 pages after our repair, 508 KB | the whole mapper: 60 KB of 128 KB, 3.9 MB of 4 MB |
| after every program | reads CCP and BDOS from the floppy | from a copy in the video memory; a checksum tells when a program has overwritten it, then from the floppy |
| function keys | STAT, SUBMIT, PIP, DDT, network programs | DIR, COPY, TYPE, REN, ERA, and with SHIFT A:, B:, H:, SUBMIT, SAVE |
| a drive that does not exist | error, then the old drive | the same; the system never starts on it |

The CCP looks at A: after every program, so a CP/M disk must stay in the drive.

## Versions

- **0.5**: MSX1, also with a memory mapper that the computer itself does not set up.
- **0.4**: 360 KB disks, with the same layout as in Yamaha's CP/M. The question for the other diskette accepts only RETURN.
- **0.3**: drive B:, also with a single drive. NEWDISK formats and prepares disks. COPY 1.1 reads several files before it writes.
- **0.2**: BBC BASIC; it switches CAPS on, because its keywords must be capitals. Bug fixed: calls to the MSX ROM changed the second register set of the Z80 (AF', BC', DE', HL'). BBC BASIC
  needs it, and LIST printed garbage; other programs could have failed too.
- **0.1**: the first version.

## Building

You need Python 3 and Microsoft's M80.COM (not included). `M80=/path/to/M80.COM python3 mksystem.py` makes `build/CPM.SYS`,
sectors 1 to 20 of the disk. `M80=/path/to/M80.COM python3 mkdisk.py OUT.dsk langs/*` makes the whole disk with the files
in `tools/`; with `-1` before the name it makes the 360 KB one. `python3 bbcbasic/build.py` makes `langs/BBCBASIC.COM`, about 40 seconds the first time. `core.py` rewrites the Digital
Research source for M80 on the fly; `dri/` holds it unchanged. Compared with the CP/M in the Yamaha ROM, CCP and BDOS differ
only in serial numbers, the spelling of messages and one later patch of Digital Research.

## Programs and where they come from

Terms checked on 2026-12-25 on the authors' own pages.

**On the disk** (25 files):

| Program | Terms | More |
|---|---|---|
| PIP, STAT, ED, SUBMIT, XSUB, ASM, LOAD, DUMP, DDT (Digital Research) | free since 2022, "CP/M and its derivatives" | [licence](http://www.cpm.z80.de/license.html), [programs](http://www.cpm.z80.de/binary.html) (`cpm22-b.zip`), [sources](http://www.cpm.z80.de/source.html) |
| CCP and BDOS, the core of CP/M (Digital Research) | the same | `dri/` here |
| BDS C 1.50a: compiler, linker, library (Leor Zolman) | public domain since 20 Sep 2002 | [author's page](https://www.bdsoft.com/resources/bdsc.html) with manual and sources |
| F83 Forth 2.1.0 (Henry Laxen, Michael Perry) | public domain according to its distribution disk | [ForthHub/F83](https://github.com/ForthHub/F83) |
| BBC BASIC (Z80) 3.00 (R. T. Russell), with an MSX part of our own | free, also changed, with acknowledgement | [author's page](https://www.bbcbasic.co.uk/bbcbasic/z80basic.html), [sources](https://github.com/davidgiven/cpmish/tree/master/third_party/bbcbasic), our changes in `bbcbasic/` |
| COPY, NEWDISK, samples HI.ASM and HELLO.C | our own | here |

`cpm22-b.zip` also has DUMP.ASM, left out because one record of it is damaged, and DSKMAINT.COM, a disk tool of Xerox.

**Not on the disk, but free.** We have not tried these on MSX yet:

| Program | Terms | More |
|---|---|---|
| ZSM4, macro assembler | GPL 2 | [hperaza/ZSM4](https://github.com/hperaza/ZSM4) |
| TED, screen editor | GPL 2 | [hperaza/TED](https://github.com/hperaza/TED) |
| CamelForth | GPL 3 | [in cpmish](https://github.com/davidgiven/cpmish/tree/master/third_party/camelforth) |
| Z8E, debugger | source published, terms not clear to us | [hperaza/Z8E](https://github.com/hperaza/Z8E) |
| FreeCalc, spreadsheet | source published, terms not clear to us | [hperaza/FreeCalc-Z80](https://github.com/hperaza/FreeCalc-Z80) |
| PASTA/80, compiler for Turbo Pascal 3 programs; runs on a modern computer | GPL 3 | [pleumann/pasta80](https://github.com/pleumann/pasta80) |
| uplm80, PL/M compiler, can rebuild PIP, STAT, ED and SUBMIT | GPL 3 | [avwohl/uplm80](https://github.com/avwohl/uplm80) |

**Not on the disk, because they are commercial.** If you have your own copy, it can be used here. The links only tell about them:
[Turbo Pascal](https://en.wikipedia.org/wiki/Turbo_Pascal), [MBASIC](https://en.wikipedia.org/wiki/MBASIC),
[M80 and L80](https://en.wikipedia.org/wiki/Microsoft_MACRO-80), [WordStar](https://en.wikipedia.org/wiki/WordStar),
[dBASE](https://en.wikipedia.org/wiki/DBase), [muLISP](https://en.wikipedia.org/wiki/MuLISP). We tried Turbo Pascal and MBASIC.
Everything from the [Yamaha](https://www.msx.org/wiki/Yamaha_YIS-503IIIR) ROM is left out too; with your own ROM, [make a disk from it](yamaha/README.md).

To make a disk with more programs, name their files after `langs/*` in the `mkdisk.py` command above.

**Other places:** [The Unofficial CP/M Web Site](http://www.cpm.z80.de/), [cpmish](https://github.com/davidgiven/cpmish) (a free
CP/M system), [CP/M](https://en.wikipedia.org/wiki/CP/M) on Wikipedia, [openMSX](https://openmsx.org/), the emulator used for our tests.
