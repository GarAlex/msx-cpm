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
class network and were kept in a RAM disk, drive H:. We saved the ROMs of a real one with a small program from an SD card.

**It could already read floppies.** The BIOS in that ROM calls the MSX disk ROM through the documented hook at FFA7h. So a
bootable disk needed only a boot sector of 71 bytes that loads the same code at the same address. It worked in the emulator.

**Then a real Sanyo stopped at a blue screen.** Only the function key line was there. In the emulator the same machine worked
with 128 KB and stopped with 64 KB. Yamaha's BIOS knows that a 64 KB computer cannot have the RAM disk and removes it from its
drive table, but it clears the wrong entry: G: (the floppy drive in 360 KB format) instead of H:. Then it formats a RAM disk that
does not exist, on top of itself. The YIS-503IIIR has 128 KB, so nobody noticed. The same routine never ended with 4 MB.

**With that routine repaired it worked** on the Sanyo, also with a memory mapper, with Turbo Pascal running from the RAM disk.

**But it could not be shared.** The disk contained Yamaha's code, and a tool that takes it from the user's own ROM would help only
the few people who have that computer. CP/M itself, however, may be distributed freely. Only the BIOS was missing: the part every
computer maker had to write. So we write one for MSX.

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

## What may go on the free disk

Checked on 2026-12-25 on the authors' own pages. "Source" means we can build it ourselves.

| Program | Terms | Source |
|---|---|---|
| PIP, STAT, ED, SUBMIT, ASM, DDT (Digital Research) | free since 2022, "CP/M and its derivatives" | PL/M for the first four, assembler for ASM; for DDT only the program |
| BDS C 1.x compiler, linker, library (Leor Zolman) | public domain since 20 Sep 2002 | yes |
| F83 Forth (Laxen, Perry) | public domain according to its distribution disk | yes, in Forth |
| BBC BASIC Z80 (R. T. Russell) | free, also changed, with acknowledgement | yes |
| ZSM4 assembler, TED editor (Hector Peraza) | GPL 2 | yes |
| Z8E debugger, FreeCalc spreadsheet | source published, terms to be checked | yes |
| CamelForth | GPL 3 | yes |

PASTA/80 (GPL 3) is a Turbo Pascal 3 compatible cross compiler: it runs on a modern computer, its programs run on CP/M and
may be distributed. The PL/M tools can be rebuilt with uplm80 (GPL 3).

On `cpm22-free.dsk` now: the Digital Research tools with XSUB, LOAD and DUMP, BDS C 1.50a, F83 2.1.0, BBC BASIC 3.00 with an MSX part
of our own (see `bbcbasic/`), our COPY and NEWDISK, and two small samples, HI.ASM and HELLO.C. 25 files. The Digital Research programs are from `cpm22-b.zip` of The Unofficial CP/M Web Site. Its DUMP.ASM
is left out, because one record of it is damaged, and so is DSKMAINT.COM, a disk tool of Xerox.

Not on the free disk: Turbo Pascal, MBASIC, M80 and L80, WordStar, dBASE, muLISP, and everything from the Yamaha ROM.
