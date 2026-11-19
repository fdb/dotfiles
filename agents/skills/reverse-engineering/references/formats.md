# File and data formats

For a file format, a save file, a resource archive, a record layout, or the data of an old program, when the goal is a reader, a viewer, a converter or an editor.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Take the format from the loader when there is one; from samples otherwise. A second implementation is a reference to be cited and then checked.
- Prove a layout by arithmetic: the pieces must tile the file.
- Record a layout as observed on the samples at hand. It is a rule only after it held on samples not used to derive it.
- Fail loudly on anything not understood. A parser that skips unknown data hides the next discovery.
- When a standard decoder almost works, find the first byte that differs from known content.
- Keep each sample's hash, and never modify a sample.
```

## Sources, in order

1. **The loader.** The routine that reads the format in the original program defines it. Read the format off the loader field by field.
2. **A second implementation.** An open reimplementation of the engine, a source port, or a community tool is a format reference. Cite the file and line of each formula you take from it, note its licence, and remember that it describes its own behaviour, which you have not yet compared with the original.
3. **Samples.** Many files, compared with each other and with what the program shows for them.
4. **Documentation**, including the original manual, which names the concepts and their units.

## Working from samples

- Collect several samples that differ in known ways. The best pair is one you make: save, change one thing in the program, save again, and compare.
- Look for the usual structure: a magic word, a version, sizes, a table of chunks with tags and offsets, then payloads. Chunked formats with four-character tags and lengths are common, in both byte orders.
- Test a layout hypothesis by arithmetic: the pieces must tile the file.
- Find record sizes from the distance between repeated markers or names.
- Decode one record against something known: a name, a dimension, a date, a value visible in the program.
- Text may be in an old encoding of its platform. Numbers may be variable-length, fixed-point, or in a platform's old floating-point format.
- Compression is often a standard method with a twist: a different window size, a missing header, a run-length scheme whose special value means something else than in the textbook version. When a standard decoder almost works, compare its output with a sample whose content you know and find the first byte that differs.
- The same content stored in two forms (an editable and a compressed or published form of one document) must decode to the same payload. That is a strong check and costs nothing.

## When no tool supports the format

- A newer version of a bytecode or container than the tools know: the engine's own source usually defines the tables (opcode lists, record definitions). Generate your tables from that source file by script, so that the next version is one command away.
- Write the parser in layers and check each before the next: the header, then the tables, then the string storage, then the code or payload. Strings alone are already most of an overview.
- When the order or width of fields in a structure is unknown, try the candidate layouts by script and score each by what must hold for a right one: offsets inside the file, lengths that tile, text that is printable, counts that match. Keep the diagnostic scripts; a layout that scores well on one sample must also score well on the others.

## Old platforms

- **Disc images.** Mount or extract the image with a tool that understands the old file system. Files of some systems have two forks, a data fork and a resource fork with typed, numbered resources; keep both, and expect ordinary tools to drop one.
- **Running it.** An emulator of the old machine, booted from the original media, runs the program so that its behaviour and its output files can be observed. This is the ground truth for a viewer or a rebuild.
- **Executables of retired systems** have their own container formats, with sections that may be pattern-compressed and a table of contents through which constants are loaded. Resolving that table turns thousands of opaque loads into named constants.
- **Authoring tools** stored projects as chunked files with a cast of members (images, sounds, text, scripts). The script source is sometimes kept beside its bytecode; look for it before attempting to decompile the bytecode.
- **Game data** of the era is a flat archive plus map, texture and palette files. A source port's code is the reference for the formulas, which are full of fixed-point arithmetic and conventions that look wrong until compared with the original.
- **Reflection data.** A program with a property system carries tables of property names and types. They give the schema of its files even where the default values are applied in code and cannot be read from a table. Say where such a boundary was reached.

## Rules for the notes

- Record a layout as observed on these samples. It becomes a rule only after it held on samples you did not use to derive it.
- Accept an unknown block only in the exact form in which it was seen, and fail loudly on anything else. A parser that skips what it does not understand hides the next discovery.
- Keep a baseline file with the hash of every sample and what the parser extracts from it, and run it as a test.
- A formula that was verified against the original is marked as such in the code, with its source, so that a later session does not "fix" it. A tested approximation that was kept is recorded with what was tried.

## Checking a reader

- Round trip: read and write back a sample, and compare bytes.
- Crafted input: make a file of your own and load it in the original. A format you can write, and that the original accepts, is understood.
- A second parser for the same field in another language, for the fields that everything depends on.
- For visual data, render it and compare with a screenshot from the original, by a difference image and not by eye alone.

## Before you report

- The reader passes on samples that were not used to derive it.
- Unknown fields and blocks are listed as unknown, with the exact form in which they were seen.
- A round trip, a crafted input accepted by the original, or a comparison with the original's output supports each claim of understanding.
- Formulas taken from another implementation carry its file and line and are marked as checked or unchecked against the original.
