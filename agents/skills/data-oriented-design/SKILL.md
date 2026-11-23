---
name: data-oriented-design
description: Design and review data layout for performance in systems languages (Rust, Zig, C, C++). Covers reasoning from the data and the hardware, back-of-the-envelope cache cost, shrinking the most numerous struct (indices instead of pointers, out-of-band flags, struct-of-arrays, sparse side tables, tag encodings instead of polymorphism), copy-on-write and paged storage for large shared data, string interning, and verifying with size, cache and allocation measurements. Use when designing or reviewing structs, containers, ECS/AST/IR/geometry layouts, storage for many elements, data passed between pipeline stages, or when code is slow, memory-hungry, allocation-heavy or cache-unfriendly. Also use when the user mentions data-oriented design, DoD, Mike Acton, cache misses, padding, or memory footprint.
---

# Data-oriented design

A program transforms data from one form into another, and on current hardware the cost of that is mostly memory traffic. This skill is the working method distilled from three talks: Mike Acton (CppCon 2014) for the method and cost reasoning, Andrew Kelley (Handmade Seattle 2021) for shrinking structs in practice, and Mark Elendt (CppCon 2018, Houdini) for large, long-lived data shared between processing stages. `references/sources.md` has what each talk claims, with numbers and timestamps. `references/languages.md` has the Rust, Zig and C++ specifics.

Apply it to the data there is a lot of, or the loop that runs a lot. Code that touches a handful of objects once does not need it.

## 1. Start from the data

Before proposing a layout, write these down. If you cannot answer one, measure it or ask; a guess here decides everything after it.

- **What the elements are and how many**: minimum, typical, maximum. Houdini has to work for 1,000 particles while an artist sets up a shot and for a billion in the final run, with the same structures.
- **Which transforms run over them, and how often**: rank cases by p(call) × count. Solve the most common case first, and leave the generic case slower.
- **Which fields each transform reads and writes.** Fields read together belong together; fields never read in the hot loop belong elsewhere.
- **The distribution of values**: how many elements are dead, empty, default, constant, or share the same string. Encodings and side tables depend on this, so measure it on real input, not uniform random data.
- **The target hardware**: cache line size, cache sizes, core count. Measure on the machine (`sysctl hw.cachelinesize` on macOS, `getconf LEVEL1_DCACHE_LINESIZE` or `lscpu` on Linux). Apple M-series lines are 128 bytes; most x86 lines are 64. Name the finite set of targets instead of designing for "any machine".

"Where there is one, there are many." Write transforms over slices of elements, and look along the time axis as well: a decision made every frame or every call may be the same decision many times.

When different contexts have different common cases (Acton's in-game versus in-editor transforms), treat them as different problems with different code.

When users supply the data and you cannot know its distribution in advance (Houdini's attribute data), make the representation adapt at runtime: compress constant pages, intern repeated values, and measure on real scenes.

## 2. Estimate the cost before profiling

Orders of magnitude, per level: a register is free, L1 is a few cycles, L2 roughly 10–20, L3 several tens, DRAM 200 or more. Arithmetic, including multiply and square root, is cheaper than a DRAM read. A syscall (which `malloc` can trigger) is among the slowest things on the list. Look up or measure the numbers for the actual target.

Three quick estimates:

- **Bytes used per cache line.** For each line the loop pulls in, how many bytes does it use? Acton's `GameObject::update` used 8 of 64 bytes (about 90% waste). Packing just the fields the loop reads, 32 elements at a time, filled six input lines and two output lines and gave about a 10x speedup. Then compare the work per line with the fetch cost per line (~200 cycles) to see which one bounds the loop.
- **Information density.** Log a field's value every iteration, compress the log (`gzip`, `zstd`), and divide compressed bits by iterations. Acton's spawn flag carried 0.73 bits per frame while costing two cache lines per frame: 99.9% of the traffic was noise.
- **Compute versus store.** Store a derived value in the hot data only when recomputing it costs more than the memory it occupies, across every element and every pass. Kelley's compiler stopped storing token end positions and line/column numbers, because they are cheap to recompute when an error message needs them. Elendt keeps a string's hash next to it, because hashing a long string again on every lookup costs more than four bytes.

## 3. Shrink the struct you have the most of

Kelley's procedure: find the type with the most instances in memory and make each instance smaller without losing information. Report bytes per element before and after. Each technique below has a cost; note when it does not pay.

1. **Indices instead of pointers.** A `u32` index into an array is half a 64-bit pointer, lowers the struct's alignment, and survives the array growing and being saved to disk. Use a distinct index type per array, or the compiler stops catching mixed-up indices (Kelley's warning). See "Handles are the better pointers" (Weissflog).
2. **Store flags out of band.** Instead of a `bool alive` in each element, keep alive and dead elements in separate arrays. The information is still there (which array an element is in), the field is gone, and the loop over live elements no longer loads and branches on the flag. Acton's rule says the same: store each state separately, store same states together, and no state value is needed. Seven bools mean 128 states that every function has to reason about.
3. **Struct of arrays.** One array per field removes padding between elements (Kelley: 160 KB to 91 KB for 10,000 monsters) and lets each loop read only the columns it needs. Keep fields that are always read together in one small struct inside a column.
4. **Sparse data in side tables.** If 90% of elements have an empty field, move that field to a hash map or sorted array keyed by element index. Kelley: 366 KB to 198 KB.
5. **Encodings instead of polymorphism.** Replace a tagged union sized to its largest variant (or a class hierarchy) with: a small tag, a fixed common payload, and an `extra` array that only some tags use. Fold common flag combinations into the tag itself (`human_naked`, `human_clothed`, `bee_yellow`). Choose the encodings from the measured distribution. Zig AST nodes went from 120 bytes to 15.6 on average, and ZIR instructions from 54 to 20.3.
6. **Drop or narrow what you can derive.** Recompute line/column, end positions and parsed literals on demand. State explicit limits and narrow integers to match them: Zig limits source files to 4 GB so offsets fit in `u32`. Zig tokens went from 64 bytes to 5.

A layout made of plain arrays (tags, common data, extra, string table) can also be written and read with a single `writev`/`readv`, which is how Zig caches its IR.

## 4. Large, long-lived, shared data

For data that stays in memory and passes through many stages (geometry, scene graphs, documents, simulation state), Elendt's Houdini patterns:

- **Share columns between stages, copy on write.** Each stage's output shares the columns it did not touch with its input. A stage that adds colour creates one new column and shares the positions.
- **Paged columns.** With flat arrays, moving one point of a 20M-point mesh copies 240 MB. With fixed-size pages (`page = i >> BITS`, `offset = i & MASK`), copy on write copies one page, and appending never moves existing pages.
- **Constant-page compression.** A page whose values are all equal is stored as one value. Memory drops, and "set all to blue" becomes one write. Indexing gets slightly more expensive, which pays off at scale.
- **Pages as units of parallel work.** One thread per page, with no shared writes.
- **Intern repeated values.** Strings attached to elements repeat (one user copied a 15 MB stylesheet onto 1,000 primitives). Store them once, refcounted or in a pool, with the hash precomputed.
- **Put ownership in the type.** Lookups take a borrowed value and never allocate; inserts take an owned one; static literals cost nothing at startup. One project cut `malloc` calls 20x by moving off a plain owned string type.

## 5. Growing storage moves data

Growing an array moves its elements. Any pointer into the array, or any element that points into itself, is then invalid. Use indices or handles into growable storage. Language specifics (C++ `realloc` and trivial relocatability, Rust moves and `Pin`, Zig `ArrayList`) are in `references/languages.md`.

## 6. Smells to flag in review

- Bools or small enums inside the hot struct, each pushing fields onto more cache lines.
- A per-element decision inside the loop that the caller already knows for the whole batch (root versus child node, in-editor versus in-game). Split the loop.
- Ghost reads: member fields or getters re-read inside a loop. Read them into locals before the loop, even when it seems obvious the compiler should. Acton showed Clang and MSVC both failing to do this.
- Generic names (`Node`, `Object`, `Entity` base classes) and virtual `update()` called per element over large collections. They hide which data and which code get loaded.
- Constructors that compute values the caller always overwrites (Ogre's generated default names).
- Strings or filenames used for closed sets or identity. Use an enum, an interned ID, or a hash computed offline.
- Work repeated at runtime that could run once offline: string hashes, pre-multiplied matrices, baked tables.
- 64-bit pointers or sizes where a stated limit allows 32-bit indices.
- One large variant inflating every element of a tagged union or enum.
- One heap allocation per element, or per element per stage.
- Stored values that are cheap to derive: line/column, end offsets, cached lengths of fixed tokens.

## 7. Costs outside the hot loop

- **Debug builds.** Developers live in them. Elendt measured `std::vector` growth at half the speed of `realloc` in debug builds. In Rust, raise `opt-level` for dependencies in the dev profile.
- **Startup time.** No allocation in static initialisers. Use evaluation the language guarantees at compile time (Rust `const`, Zig `comptime`, C++20 `consteval`); C++ `constexpr` on its own only permits compile-time evaluation, and Elendt found one compiler silently computing a "constexpr" hash at runtime.
- **Compile time.** Generic code multiplies it: OpenVDB needed 6.5 GB of compiler memory per file under GCC 6.3. Keep the code that does not depend on the type outside the generic layer.

## 8. Verify

State the target number before changing anything: bytes per element, cache misses per element, nanoseconds per element, or allocations per operation. Then:

- Assert the size of hot types at compile time (`const _: () = assert!(size_of::<Token>() == 8);`, `comptime std.debug.assert(@sizeOf(Token) == 8)`, `static_assert(sizeof(Token) == 8)`), so a later added field fails the build instead of regressing quietly.
- Benchmark with realistic distributions and counts, on the target hardware, in release and in debug.
- Compare cache misses with bytes read: if a loop reads N bytes and misses M lines, M × line size / N tells you how much of each line was wasted.
- Count allocations per operation.
- Report before and after, the way Kelley did: bytes per element, and wall-clock time on a real workload.

Tools: `perf stat -e cache-misses,cache-references`, cachegrind, heaptrack or DHAT on Linux; Instruments (CPU Counters, Allocations) on macOS; VTune or Superluminal on Windows; Tracy anywhere; the `dhat` crate in Rust.

## Where the sources overreach

- Acton's bans on templates, the STL, exceptions and LTO/PGO were house rules for 2014 consoles. The method transfers; those rules do not automatically.
- Encodings and out-of-band state cost readability. Keep one function that decodes each encoding, and apply them to the type you have millions of, not to everything.
- Indices give up the type checking pointers had unless each array has its own index type.
- Elendt's `realloc`-based array is only correct for types that can be moved by copying bytes.
- None of this replaces measurement. The estimates tell you where to look and whether a result is in the right order of magnitude.
