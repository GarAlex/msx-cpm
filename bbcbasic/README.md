# BBC BASIC (Z80) for CP/M on MSX

This is an **altered version** of R. T. Russell's BBC BASIC (Z80) 3.00. Copyright 1984-2000 R. T. Russell; the terms are in
`src/COPYING`: free to use, change and redistribute.

- `src/`: the sources as published in [cpmish](https://github.com/davidgiven/cpmish) by David Given, unchanged by us.
- `MSXTERM.MAC`: our part, in place of the original PATCH.Z80: cursor and screen, INKEY with time limit, TIME from the MSX
  interrupt (exact at 50 and 60 Hz), the MSX editing keys.
- `build.py`: rewrites a few names for M80 and links the modules at the original addresses.
- `bbcbasic.txt`: the author's description.

Keywords must be capitals; small letters are for names of variables. So CAPS is switched on at the start, as on the BBC Micro, and
set back by `*BYE`. With SHIFT you get small letters.

Graphics, colour and sound statements still answer "Sorry". Leave BASIC with `*BYE`, stop a program with ESC.
