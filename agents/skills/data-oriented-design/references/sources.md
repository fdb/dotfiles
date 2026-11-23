# Sources

Transcribed with Whisper (large-v3-turbo) in November 2026. Timestamps refer to the recordings named below.

## Mike Acton, "Data-Oriented Design and C++", CppCon 2014 keynote

Video: https://www.youtube.com/watch?v=rX0ItVEVjHc. Slides: CppCon/CppCon2014 repository on GitHub, `Presentations/Data-Oriented Design and C++`. Acton was engine director at Insomniac Games; context is console games with 16 or 33 ms frames.

- Principles (12:00): the purpose of every program is to transform data; if you don't understand the data, or the cost of solving the problem, or the hardware, you don't understand the problem; different data is a different problem; everything is a data problem, including usability, maintenance and debuggability; solving problems you probably don't have creates problems you definitely do; latency and throughput are only the same in sequential systems; where there is one there are many, look along the time axis; the more context you have, the better the solution; the cost of data extends back through disk, build and source data to the artist.
- Three big lies (17:00): software is a platform (the hardware is); code should be designed around a model of the world (a chair, physics chair, static chair and breakable chair share almost nothing in how their data is transformed); code is more important than data. Consequences he lists: poor performance, concurrency, optimisability, stability, testability.
- Dictionary lookup (26:00): keys and values stored apart, because a search reads many keys and one value.
- Cost (29:00): L1 ~3 cycles, L2 ~20, RAM 200+; sqrt 15–30. In his example the compiler's share of the problem is about 10%; memory is the rest.
- GameObject::updateFoo (32:00): 8 of 64 bytes used per line; packing the read fields into a 12-byte input struct and 4-byte output, 32 at a time, fills 6 + 2 lines; ~5.33 iterations per line × ~40 cycles of math ≈ 213 cycles versus ~200 per fetch; about 10x faster. Also easier to maintain and debug, because the cost of a change is visible.
- Bools in structs (41:00): low information density, and a bool can push a hot field onto a second line, doubling the read cost.
- Ghost reads (43:00–48:00): MSVC re-read a member bool every loop iteration; Clang handled one level and failed when the call was nested in another loop. Hoisting the reads and loop-invariant branches fixed both.
- Information density (48:30): print `is_spawn` per frame, zip it: 915 bytes over 10,000 frames = 0.73 bits per frame, against ~1.28 MB of cache lines read: 99.9% noise. Alternatives: make the same decision for 512 elements per line, combine with other transforms read at the same time, or schedule the spawn into a future frame's command buffer and skip the check meanwhile.
- Ogre `Node` review (54:00): layout fixed by the ABI, many bools (7 bools = 128 states), a generic name implying one-at-a-time design when the common case is a hierarchy, virtual updates leaving instruction cache unmanaged, a default constructor generating a name that is overwritten, strings and filenames as under-specified constraints. Rule: the best code is code that doesn't need to exist; do it offline, do it once (precomputed string hashes, pre-multiplied matrices, sparse or affine matrix code).
- Fixing (+00:02:00 in the second half; ~61:00): organise (split states so each can be reasoned about), triage (p(call) × count, per context), reduce waste in the top case, repeat inside it. `translate` split into local/world/parent functions over lists of nodes; world split again into roots and children.
- Q&A highlights: start anywhere, with the most common transform, one step at a time; know the min, max and average of your target hardware range; reason about cache use from the profiler's miss rate and the number of reads.
- Dated or contested: no templates, no STL, no exceptions, no RTTI, "LTO/PGO are garbage", "a template is a poor man's text processor". House rules for 2014 consoles.

## Andrew Kelley, "A Practical Guide to Applying Data-Oriented Design", Handmade Seattle 2021

Video: https://vimeo.com/649009599 (official), re-upload https://www.youtube.com/watch?v=IroPQ150F6c. Kelley leads the Zig Software Foundation. He credits Acton's talk and Richard Fabian's book "Data-Oriented Design".

- Memory model (04:30): L1/L2/L3/RAM each an order of magnitude slower; math is cheaper than an L1 read, so recomputing can beat memoising; a kernel call (possibly from malloc) is among the slowest operations.
- Strategy (09:00): find the struct you have the most of in memory and make it smaller.
- Alignment and size rules (10:00): struct alignment is its largest field's; size rounds up to alignment. `u32,u64,u32` = 24 bytes, reordered = 16; one added bool = 24 again.
- Indices instead of pointers (14:00): 32 → 16 bytes, lower alignment. Warning about losing type safety; recommends "Handles are the better pointers" by Andre Weissflog (https://floooh.github.io/2018/06/17/handles-vs-pointers.html).
- Booleans out of band (17:00): alive and dead monsters in separate arrays; 24 → 16 bytes, 12 with indices; the loop over live monsters has no load or branch for the flag. Kelley says this answered his question from Acton's talk about where the state should go.
- Struct of arrays (19:00): 7 bytes of padding per element removed; 160 KB → 91 KB for 10,000 monsters; in Zig a one-line change to `MultiArrayList`.
- Sparse data in hash maps (21:00): if 90% hold nothing, move held items to a map keyed by index; 366 KB → 198 KB including container overhead.
- Encodings instead of polymorphism (23:30): tagged union 32 bytes; base-struct polymorphism 24; encoding (tag + common payload + extra index, flags folded into tags like `human_clothed`, `bee_yellow`) 17 bytes average for an assumed distribution. Choose encodings according to the measured distribution.
- Zig compiler case study (30:00): tokens 64 → 5 bytes (offset + tag; line/column computed lazily, end position re-tokenised, literals parsed later, 4 GB source limit allows u32); AST nodes 120 → 15.6 bytes average with multiple encodings per node kind; parsing 22% faster wall-clock. ZIR 54 → 20.3 bytes average (u32 source locations whose meaning depends on the encoding, references that encode simple values like true/false directly), a further 39% wall-clock reduction. With a thread pool over files, 8.9 million lines per second for that stage. ZIR is four arrays (tags, common data, extra, string table) saved and loaded with one `writev`/`readv`.

## Mark Elendt, "Patterns and Techniques Used in the Houdini 3D Graphics Application", CppCon 2018

Elendt has worked on SideFX Houdini's low-level libraries since 1989 and is the main author of the Mantra renderer.

- Scale (19:00): simulations with 1.1 billion particles and 500 million voxels, yet the same structures must be fast for a thousand while the artist sets up the scene.
- Wrapping and migration (33:00–38:00): `UT_` prefixes as namespaces; deprecated method with the std name, kept for several releases, then a `using` alias to the std type; third-party types wrapped (`UT_Map` over a renamed copy of Boost) so higher layers never name them; renaming Boost's namespace took one engineer six months.
- `UT_Array` grows with `realloc` (37:00): faster than `std::vector` in their test, 2x in debug builds; only valid for byte-movable types; breaks `std::string`, `llvm::SmallVector`, and `std::function` on some platforms.
- Geometry as struct of arrays (42:00): points and primitives with arbitrary attributes, one array per attribute.
- Copy on write between nodes (44:00): each node caches its output; unchanged attribute arrays are shared.
- Paged arrays (47:00): a 20M-point mesh's positions are 240 MB; with pages, editing one point copies one page, and appending never copies old pages. Constant pages stored as one value. Pages are natural units for threads (Q&A).
- Strings (49:00): a 15 MB stylesheet on 1,000 primitives = 15 GB. `UT_StringHolder` (refcounted holder with length and hash) and `UT_StringRef` (union of borrowed literal pointer or holder pointer, length 0 meaning "holder") share one layout; the holder subclass adds no data. `find` takes a ref, `insert` a holder. Moving one project from `std::string` cut `malloc` calls 20x. Static holders avoid startup allocation via an unsafe ref-to-holder cast; a `constexpr` hash worked on one compiler and silently ran at runtime on another.
- Reflections (61:00): don't adopt a feature before toolchains are ready (templates in 1992); don't overuse inheritance; performance is hard to retrofit, so design with it in mind; beware template abuse (OpenVDB: 6.5 GB compiler memory per file on GCC 6.3); trust no compiler, OS, library, or your own code.
- Q&A: error handling through a global error manager, which he calls the worst in the industry; testing by running node networks on input data and comparing outputs; node graphs serialised to text so they can be diffed; jemalloc on Linux, TBB malloc on Windows.
