# Taking an app apart

For mobile and desktop apps. The first question is always which layer holds the logic, because the tool follows from that.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Say which layer holds the logic before reading any code, and read that layer. The platform-native code of a cross-platform app is a shell.
- Cite every claim by file and line, or by module and offset. A claim without a place is not a finding.
- A library in the package may serve another product or be unused. Presence is not use; code in a release build may be unreachable.
- Look at twenty lines of a tool's real output before writing a search, and test a pattern that finds nothing on a line you know is there.
- Search the output; do not read it into context. Return places and short excerpts.
- Never print a full secret. Give its place and a prefix of a few characters.
- Do not run the app, contact any host named in it, or use any credential found in it.
```

## Unpacking

- **Android.** A store download may be a zip of split packages: a base package with bytecode, manifest and assets, and per-architecture packages with only native libraries. Decompile the bytecode with jadx, and decode the binary manifest and resources with apktool; a review needs the resources even when the logic is elsewhere. A sample from a mirror should have its signature and signer checked against the publisher.
- **iOS.** A store app is encrypted on disk. Working on it needs a decrypted copy taken from a device the user owns, then re-signing to run a modified copy. Plan this with the user; it is their device and their account. App data in an unencrypted device backup can be read and, on the user's own device, changed and restored.
- **macOS.** An app is a folder: the property list has the identifier and version, then the main executable, the bundled frameworks and libraries, and the resources. A universal binary holds the same code for two architectures; pick one for all work, since addresses differ.
- **Windows.** A portable executable with its libraries beside it. Managed (.NET) code decompiles nearly to source with an IL decompiler; native code goes to a disassembler.
- **Old platforms.** See the formats reference for disc images, resource forks and executables of retired systems.

Take the hash of the input and write it in the findings. Reuse the unpacked output of an earlier session only after checking that it comes from the same file.

## Which layer holds the logic

List the bundled libraries and assets by size before reading any code.

| Sign | Framework | Where the logic is | Approach |
|---|---|---|---|
| a framework runtime library and one large compiled application library | Flutter | Dart compiled to machine code | strings first; a Dart-aware tool for the app's own code |
| a script bundle in the assets, a JavaScript engine library | React Native | JavaScript, often compiled to engine bytecode | a bytecode decompiler if compiled, else a formatter |
| a browser runtime framework and a packed application archive | Electron | JavaScript in the archive, sometimes compiled to engine bytecode | unpack the archive; see below |
| web assets loaded into a web view | hybrid or web-view app | JavaScript and HTML in the assets | the website reference |
| a managed runtime with assemblies, or a metadata file with one large native library | Unity or .NET | C# | an IL decompiler, or a metadata dumper for the ahead-of-time compiled form |
| WebAssembly modules | any | compiled code | convert to text form, or decompile; names survive if not stripped |
| none of these | native | the executable itself | a decompiler for the platform |

In every row but the last, the platform-native code is a shell of plugins and bridges. The app's own package or library within that shell is small and worth reading in full: it holds the bridges, and often the build configuration.

An app for a product family ships the code for all its products. A vendor library in the package is not always the one your device or feature uses, and the presence of a library does not show that it is in use.

## Data that ships as plain files

Look in the assets and resources before the code: device tables, default configuration, library configuration, certificates, translation tables, databases, machine-learning models. A table with one entry per supported device model can give the command set, the dimensions and the feature switches without reading any code.

## Compiled application code with names (Flutter and similar)

- Run a strings dump first. If private names with their mangling suffix are present, the build is not obfuscated, and the strings contain every package path, class name and method name. A count of package prefixes gives the list of libraries.
- Look up each package that is not well known in the ecosystem's registry. Its record gives versions, a repository link and an archive, and the repository can point to example projects with more than the package.
- The files of a package inside the binary are a subset of the published ones, because unused code is removed at compile time. This says nothing about the version.
- The position of a string in a dump says nothing about which library it belongs to.
- The tool that recovers the app's own code is tied to the runtime version, may have to build that runtime, and may need the user's permission in an agent session. Ask before starting.
- A listing is long. Start with the list of function headers; reduce one function to its call lines, its string and constant loads and its branches; rewrite it as pseudo-code. Read raw instructions only around a branch whose condition you need.
- Runtimes tag small integers. Constants stored into arrays or object fields can appear shifted (twice their value) while unboxed integers appear plain. If recovered bytes look like a known protocol with every byte doubled, this is the reason.
- When the library source is public, compare it with the binary by script (the constant tables of each command, for example) to learn whether the published version matches the one in the app.

## Script bundles (React Native, Electron, web views)

- Look at the first bytes of the bundle: a bytecode magic, or plain minified text. The bytecode has a version; a decompiler may not support the newest one. If it does not, the engine's own source defines the opcode table, and a header and string-table parser of your own already gives the strings (see the formats reference).
- A decompiled listing is very large and keeps original function names in comments and all string literals quoted.
- Do not search a raw strings dump of a bytecode bundle. The string table stores strings back to back, so a pattern runs from one string into the next. Search the quoted literals of the listing.
- A decompiler may split an assignment in two lines (a value into a register, then the register into a property). A one-line pattern finds nothing. Object literals stay on one line. To read a configuration module, pair the two lines by script within the module.
- Find a known string and widen to the enclosing module: the quick way to a whole configuration object.
- Where to look first: the object with the build environment, the default configuration, the settings store (its action names list every stored setting, developer ones included), the navigation route names, and the translation tables, where a translated label proves a screen ships.
- Build-time values can be in the native build configuration or inlined in the bundle. Check both; they hold different things.
- Library code is in the same listing. A literal such as "Debug" more often belongs to a library than to the app. Read ten lines around a hit before counting it.
- Long alternations with bounded repeats make a regular-expression tool refuse the pattern. A ten-line script that scans the literals is quicker than fighting it.
- An over-the-air code update library in the assets means the script can be replaced after install. The bundle in the package is then only the starting version.
- For Electron, unpack the application archive. Some apps ship compiled engine bytecode in place of source: the header, a version hash and the strings can be read, and full decompilation is much harder. Native helper programs beside the archive often hold the device or licensing work, and the messages between the script side and a helper (a pipe, a local socket) are a narrow point.
- A constant in a bundle can be changed in a copy to test a gate: alter the string-table entry, fix any integrity footer, repackage, re-sign, and run on an emulator or the user's device. The modified copy still talks to the real backend, so the limits of the security reference apply to what is done inside it.

## Native libraries and executables

- Survey in this order: the file type and architectures; the system libraries it links, which tell what it does (audio, Bluetooth, USB, networking, cryptography); the exported functions, which are the boundary to the layer above; then all symbols grouped by class or prefix.
- Desktop builds are often not stripped. A symbol listing can give thousands of names, local methods included, where the mobile build of the same code needs a decompiler pass. A vendor often ships one code base as a phone app and a desktop app; when one is hard to read, check the other.
- A library with a product-like name among the frameworks is the vendor's own code and usually the best place to start.
- Exported functions called from the script or managed layer are the vocabulary of the device layer, and each is an entry point for a decompiler.
- Debug information left in a binary gives types and line tables; look for it before reading assembly.
- A decompiler run headless with scripts is a pipeline: seed entry points, enumerate functions, export one decompiled function per file, apply names from a file. Keep the scripts and note the quirks of that decompiler's output for later readers.
- For a managed assembly with obfuscated names, script over the metadata to list types, strings and call sites by signature.

## Licensing and tamper checks

When the question is how an app decides it is licensed or untampered: list the client-side trust anchors (embedded keys, a signature check, a time check, a hosts or integrity check, a debugger check) and what each compares against. A check done only in code the user holds is a check the user can change. Report these as a review of the design; the security reference covers scope and disclosure.

## Before you report

- The layer that holds the logic is named, with the sign that shows it.
- Each claim has a place, and a level of evidence.
- For anything said to be absent, the places searched are listed.
- A statement about a feature says whether it was reached, is reachable by reading, or may be dead code.
- Versions are stated: of the app, of the runtime, and of any published source it was compared with.
