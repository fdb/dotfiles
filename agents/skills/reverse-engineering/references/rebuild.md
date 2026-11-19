# Rebuilding: a reimplementation, port or clone

For writing our own version of something that was reverse engineered: a driver, a viewer, an engine, an instrument, a scene, a whole program in another language or for the web.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Implement from the specification you were given. Do not copy or transliterate decompiled code.
- Each subsystem has a declared faithfulness class; test against that class.
- Every constant carries its source: a place in the original, a measurement, or our choice.
- Reproduce the original's quirks and make each a switch. Do not fix them silently.
- Keep the core free of input and output.
- A formula marked as verified is not changed without re-verifying it.
```

## Say what it claims to be

Before writing, declare for each subsystem how faithful it is meant to be, and show that label wherever the result is presented:

- **exact**: the same bytes or numbers as the original for the same input;
- **faithful structure**: the same algorithm and stages, with a stated tolerance;
- **in the spirit**: our own design that behaves like the original to a person;
- **model, not emulation**: built from observed behaviour, with no claim about the inside.

Different subsystems of one project can have different classes. The class decides what the test is. Without it, "looks right" becomes the test, and it is not one.

Fence the scope the same way: list what this milestone covers and what it leaves out on purpose (the packer, the copy protection, the vendor's cloud).

## Clean-room separation

When the original is someone else's code:

- The findings describe behaviour and formats. The rebuild is written from the findings, not by copying or transliterating decompiled code.
- Where the separation matters legally, use two roles: one reads the original and writes the specification, another implements from the specification without seeing the original. A fresh agent given only the findings is the second role.
- A reconstruction shown for explanation is labelled as illustrative and not as decompiled code.
- The original's binaries, assets and extracted code stay out of the repository. The rebuild uses its own names and identity and ships none of the original's assets unless the user owns the right to.
- A second analysis that must be independent sees none of the first one's code, labels or timings.

## The reference

The rebuild is checked against a reference, in this order of preference:

1. **Captured output of the original**: bytes sent, files written, frames, buffers.
2. **The original run in isolation**: released source compiled as a reference build, the original instructions in an emulator, the official component hosted alone.
3. **An independent implementation known to work**, compared on many inputs.
4. **The specification**, re-derived by an agent that has not seen the rebuild.

When released source exists, build a reference harness from it: compile it with floating-point settings that match the rebuild (no fused operations unless both use them), replace library random numbers with a shared integer generator, and compare the outputs of every scenario.

## Tests

- Keep the core free of input and output so that it runs in a test without the device, the screen or the network.
- Golden values: a hash of the output of each scenario, required to agree across the reference, the native build and the browser build. Where exact agreement is impossible, a count of structure (elements, vertices, events) and a tolerance.
- Differential tests on random and on directed inputs.
- A parity test between two forms of our own code when both exist (a compiled core and a script port).
- For visual output, difference images against the original at controlled state. For signals, the measures of the signal reference.
- The first task of each session on a long rebuild is to re-validate the pointers into the original (addresses, lines, offsets) that the plan relies on.

## The original's bugs and quirks

An original has bugs: a comparison that is not a valid ordering, an integer that should have been a float, slots that overlap. A faithful rebuild reproduces them, documents each, and makes each a switch so that the corrected behaviour can be seen beside the original. A rebuild that quietly fixes them no longer matches and nobody knows why.

## Constants and formulas

- Every constant has a source: a place in the original, a measurement, or our choice.
- A formula verified against the original is marked in the code as verified, with its source, and is not to be changed without re-verifying. Record an approximation that was tried and kept, and one that was tried and rejected.
- Defaults that the original applies in code and does not store in a table have to be collected from that code one by one; say where that was done and where it was not.

## A literate reconstruction

For a piece that must be exactly right, write the reconstruction as a document that interleaves the original listing with the recovered code and the reasoning, and declare which of the documents wins when they disagree. Corrections are added as dated blocks; the superseded text stays.

## When source appears later

If the original's source turns up after the analysis: do not rewrite the analysis. Verify it claim by claim against the source, keep the wrong claims visible with their corrections beside them, and report the score (claims checked, claims wrong, and the kind of each error). The kinds of error are the lesson for the next project.

## Demonstrations

A page that demonstrates the rebuild runs the real code (compiled for the browser), not a second implementation written for the page. A separate implementation for the demonstration is a second thing to verify, and it will drift.

## Hardware clones

A board designed from recovered firmware (a pin map, a peripheral list) is a rebuild too: generate it from code, list every value to verify against a datasheet before ordering, and state that it is untested until built. The `hardware-design` skill has the gates.

## Before you report

- The faithfulness class of each subsystem is stated where the result is shown.
- The tests compare with a reference that is not our own reading: a capture, the original in isolation, or an independent implementation.
- Golden values agree across every build of our code.
- None of the original's code or assets is in the repository.
- Known differences from the original are listed.
