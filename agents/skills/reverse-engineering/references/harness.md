# A harness to run the target under control

For a target that has behaviour over time and can be run by us: a game, a program for a console or a virtual machine, firmware in an emulator, an interactive page. Reading the code tells what it can do. A harness shows what it does, repeatably, and turns "I think this routine draws the floor" into a run that shows it.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- A claim marked observed names the script that shows it. Runs are deterministic: seeded random numbers, a controlled clock.
- Check the harness against a reference before trusting what it shows.
- Code is what executed or is reached from a known entry point. Do not disassemble linearly through data.
- State coverage as numbers: bytes classified, instructions found, share executed.
- Names are proposals until checked against behaviour; write them to the names file, not into prose only.
- The harness interprets the target. Do not run the target's code natively.
```

## What a harness does

It runs the target under a script, with no person and no window. Commands that prove enough:

| Command | Use |
|---|---|
| run N frames or steps | advance time exactly |
| press and release an input | drive the program |
| screenshot to a file | see the result; compare runs |
| dump memory, or a region | read state |
| write a byte | test what a variable does |
| write an execution-coverage file | know which instructions ran |
| load a saved state | start from a known place |
| log events (device writes, calls) | trace one action |

- For a small machine, write the emulator: a simple virtual machine or an old console is a few hundred lines when a reference implementation or a specification exists. Build it twice from one core if an explainer is planned: a native headless runner for the work, and a build for the browser.
- For a larger machine, script an existing emulator or debugger that has these hooks. For a page, the harness is a headless browser.
- For a single routine, a processor emulator that runs just those instructions with made-up inputs is enough.
- Scripts for the harness are text files that stay in the project. A claim marked "observed" names the script that shows it.
- Make runs deterministic: seed or replace the random generator and the clock. A run that cannot be repeated cannot be compared.

## Checking the harness itself

An emulator of our own can be wrong, and then everything observed with it is in doubt.

- Run its processor core against a reference implementation on many random programs and a set of directed edge cases, and require agreement on all.
- Let the whole target run to a known end under a script. A scripted playthrough that reaches the ending at a known frame checks the emulator, the input script and the understanding of the target at once, and it is the regression test for every later change.

## Coverage tells code from data

In a cartridge image or raw firmware, code and data are interleaved and nothing marks which is which.

- A linear sweep disassembles data as nonsense. Start from the reset address and the interrupt or event vectors and follow every jump and call.
- That first pass finds only what is reached directly, often less than half. The rest is reached through function pointers in data tables, addresses pushed as continuations, and vectors installed at run time.
- Two things close the gap. Add the indirect targets as entry points as you find the tables that hold them. And record execution coverage from long sessions, then feed it to the disassembler: an address that executed is code.
- Play sessions visit what the player happens to visit. Write a scripted tour that goes to every optional place, so that coverage does not depend on chance.
- Report the numbers: bytes classified, instructions found, share that executed. They tell the reader how complete the listing is. Show never-executed branches differently in the listing.

## Formats from their loaders

Find the routine that reads the data (the level loader, the sprite routine, the save reader) and read the format off it. Then confirm by making input of your own: a crafted save that places the player in each room confirms the room format and yields a screenshot of every room.

## Re-implement a subsystem and compare

For a self-contained piece (a random number generator, an animation, a checksum, a decompressor), write it again in a scripting language and compare with the target's memory or output byte for byte. An exact match is the strongest evidence short of the source, and the re-implementation is a precise description of the piece.

## Names are data

- Keep names in plain files that the tools read: one for routines (address, name, comment), one for variables. The disassembler, the decompiler and any explainer take their labels from these files, and one command rebuilds every output after a rename.
- Proposed names from a reading session go to a per-area file first and are merged after a check.
- Check a name against behaviour in the harness where possible, and say when a name is an interpretation.
- A decompiler or pseudo-code generator of our own is a reading aid. Its output is wrong in places; say so wherever it is shown.
- Evidence that the verify commands depend on (coverage files, the playthrough script) belongs in a tracked folder, apart from scratch output.

## Idioms of the target

Small machines are programmed in a style: self-modifying operands used as variables, tail calls, a handler that is swapped to run a modal sequence, continuation addresses pushed before a jump. Recognising the style early turns many strange routines into a few patterns. Write the idioms down with one example each.

## Before you report

- The harness agrees with a reference implementation, and the whole target runs to a known end under script.
- Coverage numbers are given, and unexecuted code is shown as such.
- Each format claim is confirmed by crafted input that the target accepts.
- Each "exact" claim rests on a byte-for-byte comparison.
- Names that are interpretations are marked.
