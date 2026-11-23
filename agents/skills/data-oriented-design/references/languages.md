# Language notes

Snippets compiled and run in November 2026 with Rust 1.99.1, Zig 0.17.0 and clang++ -std=c++20. Zig's standard library changes between releases; check the version the project uses.

## Field order and padding

- **Rust**: the default `repr(Rust)` may reorder fields to reduce padding inside a struct. `#[repr(C)]` keeps declaration order. Reordering does not remove the padding between array elements, because size is always a multiple of alignment: struct-of-arrays is still needed for that.
- **Zig**: plain `struct` has unspecified layout and may be reordered. `extern struct` keeps C layout. `packed struct` packs fields to the bit, which suits a group of flags that has to stay inline (`packed struct(u8) { alive: bool, visible: bool, _: u6 = 0 }`).
- **C/C++**: declaration order is the layout. Order fields by decreasing alignment, or move to struct-of-arrays.

Check sizes: `std::mem::size_of::<T>()`, `@sizeOf(T)`, `sizeof(T)`. Rust's `-Zprint-type-sizes` (nightly) and `pahole` (C/C++/Rust DWARF) print layouts with holes.

## Typed indices

- **Rust**: a newtype per array. `NonZeroU32` inside makes `Option<Id>` the same size as `Id`.
  ```rust
  #[derive(Copy, Clone, PartialEq, Eq, Hash, Debug)]
  struct MonsterId(std::num::NonZeroU32);
  ```
- **Zig**: a non-exhaustive enum is a distinct integer type; the Zig compiler uses this for its own indices.
  ```zig
  const MonsterIndex = enum(u32) { _ };
  const i: MonsterIndex = @enumFromInt(3);
  const raw: u32 = @intFromEnum(i);
  ```
- **C++**: `enum class MonsterId : uint32_t {};` or a one-field struct.

## Struct of arrays

- **Zig**: `std.MultiArrayList(T)` stores one array per field, and also handles tagged unions (tags in one array, bare payloads in another).
  ```zig
  var monsters: std.MultiArrayList(Monster) = .{};
  defer monsters.deinit(gpa);
  try monsters.append(gpa, .{ .hp = 10, .x = 0, .y = 0 });
  const hp: []u32 = monsters.items(.hp);
  ```
- **Rust**: write the columns by hand (`struct Monsters { hp: Vec<u32>, x: Vec<f32>, ... }`), or use the `soa_derive` / `soa-rs` crates. Bevy's ECS stores components in per-archetype tables, which is struct-of-arrays plus Acton's "store same states together".
- **C++**: by hand, or a small template that holds one `std::vector` per field.

## Encodings and enum size

- A Rust `enum` or Zig `union(enum)` or C++ `std::variant` is as large as its largest variant plus the tag. Clippy's `large_enum_variant` lint flags this. The fix is Kelley's encoding: small tag, fixed common payload, rare data in an `extra` array indexed from the payload.
- In Zig, a `MultiArrayList` of a tagged union already splits tags and payloads into separate arrays, so the tag costs one byte with no padding.

## Copy on write and paged storage

- **Rust**: share a column as `Arc<[T]>` or `Arc<Vec<T>>`; `Arc::make_mut` clones it only when another owner exists. For pages, `Vec<Arc<[T; PAGE]>>` and `make_mut` on the page being written. The `im` crate has persistent vectors with structural sharing.
- **Zig**: no refcounting in std. Use an explicit refcount per column or page, or let stages produce immutable arrays owned by an arena that lives as long as the pipeline run. `std.SegmentedList` (stable element addresses while growing) was removed in September 2025 and is absent from 0.17, so write paged storage by hand.
- **C++**: `std::shared_ptr<const std::vector<T>>` per column, cloned before writing when `use_count() > 1`. Elendt's `UT_PageArray` is the model for pages with constant-page compression.

## Strings

- **Rust**: `&str` borrowed, `Arc<str>` shared and owned, `Cow<'static, str>` for "literal or owned" without allocating for literals. Interning: `lasso` (returns small integer keys), `ustr` (global interner, caches the hash).
- **Zig**: a string pool (one `[]u8` buffer plus a hash map from string to offset) and `u32` offsets as handles. The Zig compiler keeps a single string table next to its IR arrays.
- **C++**: `std::string_view` borrowed, plus a refcounted holder type. Elendt's `UT_StringRef` / `UT_StringHolder` pair has the same layout in both types, so a holder passed through a borrowing parameter can be turned back into a holder with no copy; `string_view` loses that.

## Growth and moving

- **C++**: moving elements with `realloc` is only correct for trivially relocatable types. `std::string` (small-string buffer), `llvm::SmallVector` (pointers into itself) and some `std::function` implementations break. Guard with `static_assert(std::is_trivially_copyable_v<T>)`, and check the status of trivial relocatability in the standard your compilers support before relying on it.
- **Rust**: every move is a byte copy, and `Vec` growth uses the allocator's `realloc`. Types that point into themselves need `Pin`. References into a `Vec` cannot outlive a push because the borrow checker forbids it; indices can.
- **Zig**: `ArrayList.append` may reallocate and invalidates every pointer and slice into the list. Hold indices across appends, or use `ensureTotalCapacity` first when the count is known.

## Compile-time evaluation

- Rust `const` items and `const fn` called in const context are guaranteed to run at compile time. Zig `comptime` is guaranteed. C++ `constexpr` variables are guaranteed; `constexpr` functions called elsewhere may run at runtime, so use `consteval` (C++20) or assign to a `constexpr` variable.

## Debug-build speed

- Rust: in `Cargo.toml`, `[profile.dev.package."*"] opt-level = 2` optimises dependencies while keeping your own crate debuggable.
- Zig: `-O ReleaseSafe` keeps safety checks with optimisation; use it for performance work that still needs bounds checks.
- C++: debug STL iterators and checked containers can dominate; the MSVC `_ITERATOR_DEBUG_LEVEL` and libstdc++ `_GLIBCXX_DEBUG` settings control them.
