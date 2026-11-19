# Taking firmware apart

For a firmware update file, a flash dump, or the software of an embedded device.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Describe the container first and prove the layout by arithmetic: the parts must tile the file.
- Decide what each part is separately. Different parts can hold code for different processors, tables, or erased flash. Never conclude about the whole image from one part.
- Name the processor from the code, then confirm with a disassembler on a known entry point. Sensible boot code is the confirmation.
- Test checksum candidates in both byte orders and state the range covered. Unknown results usually mean a wrong assumption one level down.
- Give addresses as part plus offset and as load address, and say how the load address was established.
- Reading is all you do. Do not write anything to a device.
```

## Getting the firmware

In order of preference: the vendor's download; the update that a companion app fetches (the app names the location, and an emulator running the app can be watched fetching it); a request to the vendor's support; a dump from a device the user owns (a debug or serial port, the flash chip); a capture of an update in transit. Record where the file came from and its hash. If a community has published a hash of the same image, compare.

## The carrier and the container

An update file is usually a vendor container around one or more images. A generic file-type tool will say "data". Read the first few hundred bytes in a hex dump before running anything.

- The carrier can be unusual: an archive with a manifest, a signed bundle for an embedded Linux updater (a manifest, a signature, and a compressed file system), or even an audio file that the device demodulates. Decode the carrier first, with its own error check, and work on the result.
- Inside, look for: a magic word, a field equal to the file size, a product name, a version, a count, and a run of records of equal length. Records of 12 or 16 bytes with rising offsets are a part table.
- Write the layout as a hypothesis and test it by arithmetic: offsets and sizes must tile the file with no gap and no overlap, and the last part must end at the stated payload size or at the end of the file. A layout that tiles exactly is right. It also shows whether there is room for a signature.
- A table entry usually has an offset in the file and a second address: a flash offset or a load address. Place all parts at their addresses; if they do not overlap and fit under a power of two, the addresses are offsets in one flash chip of that size.
- Common platforms have documented image and partition formats and a vendor tool that prints them. Use it, and parse the partition table by hand when the tool is not available.
- Extract each part to its own file, named by tag and address.

## What each part is

Per part, take the entropy, the first bytes, and the strings.

| Sign | Meaning |
|---|---|
| entropy near 8 | compressed or encrypted; look for a compression magic before assuming encryption |
| entropy 6 to 7, few strings | machine code |
| entropy 3 to 5, readable names at regular distances | a table of records: presets, parameters, fonts, translations |
| long runs of erased-flash bytes | a flash region with data at fixed places |
| a repeated marker at regular distances | a record header; the distance is the record size |
| a file-system or boot-image magic | an embedded Linux part: unpack it, then treat the programs inside as native executables |

On an embedded Linux system the programs are often not stripped, and symbol tables, debug information and the schemas of bundled databases give most of the structure without disassembly.

## Which processor

Machine code shows its architecture in a strings dump and a hex view.

- Certain two-byte instructions print as readable pairs and repeat hundreds of times in compact instruction sets. Count the return, push and pop idioms at even offsets; hundreds per hundred kilobytes is code.
- Fixed-width instruction sets show a regular pattern in every fourth byte.
- A part that opens with a run of near-identical words is a vector table of jumps or addresses. Decode the pattern by hand: compute the targets under your assumption about the instruction, and check that they land on a regular grid of handler stubs.
- A vector table of addresses is a stack pointer in RAM followed by code addresses. It need not be at the start of the part, and the handlers need not share one address range when some code runs from RAM. A finder script that assumes either will miss it; look by eye as well.
- Name the processor from the code, then confirm with a disassembler for that architecture on a known entry point. Sensible boot code (a stack or global pointer set up, a configuration register read, a coprocessor enabled) is the confirmation.
- Instruction byte order and data byte order can differ within one file.
- A device can have more than one processor, and the update file then carries code for each: parts with different architectures, and version strings for several components. Do not conclude from one part what the whole file contains.

## Checksums and signatures

- Find which fields are checksums before guessing the algorithm. If you have, or can make, two files that differ in a known place, compare them: header bytes that change with one part's content are that part's checksum, and a field that changes with any part covers the table or the whole file.
- When testing standard algorithms, compare with the stored field in both byte orders and with the complement. A test that reads the field in the wrong order rejects the right algorithm.
- Decide the coverage as well as the algorithm: the part alone, the part with its table entry, the file from a certain offset.
- For a cyclic check with unknown polynomial, two messages of equal length give a difference that does not depend on the initial value or the final inversion, so every polynomial of that width can be tried. Such a search returns about one chance hit per bit order. If it returns only unknown polynomials that do not complete with a common initial value, the model is wrong (byte order, coverage), and the vendor is not exotic.
- The program that writes or verifies the file knows the algorithm. A companion app's updater, with a function named for the check and its lookup tables, is a faster source than a search.
- A signed bundle names its trust chain: which key verifies what, and where the public key lives on the device. Map it before concluding whether a modified image could be accepted.
- A container whose only integrity check is a checksum accepts a modified file. Whether the device recovers from an image that does not boot is a separate question and decides how careful the first test must be.

## The main program

- The strings carry most of the overview: the vendor development kit's banner and build paths, log format strings (they name functions and state variables), user-interface text in each language, protocol and service names, factory and test modes, version screens.
- A development kit named in the strings identifies the chip family. Look for the kit and its documentation before disassembling the vendor's own layers.
- To follow a string to its code you need the address at which the part is loaded, which can differ from the flash address in the table. Find it from pointers: take a few strings whose use is certain, search for words that would be their addresses under a candidate base, and accept a base on which several unrelated pointers agree. A wrong base "almost works" and wastes days.
- Decompilers can cover only part of the code on an uncommon core. Note the coverage before concluding that a string has no reference, and seed more entry points (function prologues, table entries).
- Check a claim about a routine by running the original instructions in a processor emulator with made-up inputs. This needs no device and no full system emulation.
- A shipped image may be a test or calibration build. Say which build you have before reasoning about production behaviour.

## Several versions

When more than one version is available, compare strings, sizes and dispatch tables across them. A feature's first appearance dates it, a table that grows by one entry shows the entry's size, and an address that moves by the same amount everywhere confirms the base.

## Data parts

Presets, parameter tables and the like are records of fixed size. Find the size from the distance between markers or names, then decode one record against something known (a name on the device, a value from the manual). The companion app that edits these records contains their model.

## The hardware around it

- Photos of the board identify the module and the main chips from their markings and give the pinout of connectors. The user takes the photos, unplugged, with no people in the frame.
- A device's behaviour with power off and on, or before and after pairing, compared in two scans, shows which signals are its own.
- A recovered pin map and peripheral list is enough to design a test board that runs the stock firmware. Generate the board from code, list every value that must be checked against a datasheet before ordering, and say that nothing has been tested until a board exists.
- A device with a wireless interface joins only an isolated network during the work; many store the network password in plain form.

## Care

Reading firmware harms nothing. Writing it can. Keep the stock file and its hash, find the recovery path first, and make the first modified image a canary with the smallest visible change.

## Before you report

- The layout tiles the file, and the script that shows it is kept.
- Every part was examined, or is listed as not examined.
- The processor of each code part is confirmed by disassembly of an entry point.
- Each checksum is reproduced by a script over the stated range.
- The load address rests on several unrelated pointers that agree, or is marked as unknown.
- The build is identified (production, test, calibration), and the version.
