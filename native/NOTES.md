# Working on the Blood version

Every folder here is a package of the workspace: `game` (renderer and the game itself), `craft` (trucks), `sound`, `net`,
`menu`, and the programs `shot` (pictures without a window), `web` (WebAssembly) and `desktop`. `craft`, `sound`, `net` and
`menu` draw nothing and call no C, so they work the same everywhere and can be tested alone. The browser version in `../web`
is what everything is measured against. `../sim` is used as it is; `build/sim` is a copy of it made by the build.

Rules: one thread only in WebAssembly; no clock, no files and no randomness from the system inside the packages (they are
handed in); comments in plain British-style English that say why; no names of people, hosts or home folders.

Blood, learnt the hard way:
- `export PATH=$HOME/.blood/bin:$PATH`, `blood check` in a package's folder, `blood test`, `blood guide <topic>`. Package docs: `blood pkg`, `blood map --sig`.
- `let` is mutable. `mut` goes before parameters and arguments (`f(mut x)`), not for receivers (`x.push(1)` where the function has `mut x: T` first).
- `needs { .. }` comes before `fails { .. }`; a function that returns nothing leaves the return type out.
- A literal in a tuple or an if needs its type: `(0u64, 0.0f64)`; a leading-dot `.Some`/`.None` needs a known type: `let a: Option<f64> = ..`.
- `Vec.pop` fails, it gives no Option. `is .Some(x)` gives a copy or a view: change things through an index or put a new value back.
- Closures take no `mut` and can't be kept in a struct: write functions. A struct with `str` or `Vec` can't derive Copy: `.clone()`.
- Moving out of a read parameter needs `move` on the parameter. `list.sort_by { a, b => .Less }`. Raw strings `r#"…"#`.
- Conversions are methods: `x.to_f64()`, `.to_u64()`, `.cast_unsigned()`, `.to_f32().to_f16().to_bits()`.
