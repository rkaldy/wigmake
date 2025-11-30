# wigmake

`wigmake` is a small Python helper that compiles [Wherigo](https://www.wherigo.com/) cartridges from plain Lua sources. It glues together the Lua code that describes the cartridge, packages every referenced media asset, and invokes `luac` to produce a `.gwc` file that can be sideloaded into compatible players.

## Features

- Loads the core `Wherigo.lua`/`WP.lua` runtime and any number of user libraries before executing your cartridge entry point.
- Builds a media table by reading every `ZMedia` object referenced by the cartridge, failing fast when a resource is missing or has an unsupported type.
- Optional obfuscation for strings produced by `P("some text")`.
- Device-specific tweaks (`--device webwigo`, `--device OpenWIG`), test-mode helpers, and automatic build-number suffixing.
- Uses [lupa](https://pypi.org/project/lupa/) to execute Lua during the build, which keeps configuration (e.g. `Config.TestMode`) in sync with the compiled output.

## Requirements

- Python 3.8+.
- [`lupa`](https://pypi.org/project/lupa/) (`pip install lupa`).
- A Lua 5.1 `luac` binary available on `PATH` or provided via `--luac-path`. The repository already contains pristine Lua 5.1.5 sources under `lua-5.1.5/` if you need to build it yourself.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r <(printf 'lupa\n')
# Optional: build luac 5.1 locally
(cd lua-5.1.5 && make linux)

./wigmake path/to/main.lua \
  --library path/to/shared/lib \
  --gwc build/MyCartridge.gwc \
  --device webwigo \
  --player-name "Tester" \
  --with-buildnr \
  --test-mode
```

The `main.lua` file must `return Cartridge` to signal that compilation succeeded. When `--with-buildnr` is set, `wigmake` stores the last build number in `_buildnr` next to the main file and increments it on every run.

## Command reference

| Flag | Description |
| --- | --- |
| `-g, --gwc` | Output `.gwc` path. Defaults to `<main file>.gwc`. |
| `-l, --library DIR ...` | Additional directories that contain Lua files referenced by the cartridge. All `*.lua` files in each directory are concatenated in the build order. |
| `-c, --config key=value ...` | Extra entries written into the `Config` table before your code runs. |
| `-o, --obfuscate KEY` | Enables `P("...")` string obfuscation with the provided key via `Compiler.obfuscate`. |
| `-p, --luac-path PATH` | Custom path to the `luac` executable. |
| `-d, --device DEVICE` | Device-specific fixes (`OpenWIG`, `webwigo`, …). |
| `-n, --player-name NAME` | Player name stored alongside the cartridge metadata. |
| `-b, --with-buildnr` | Appends an incrementing build number to the output filename. |
| `-t, --test-mode` | Enables emulator-friendly behaviour (visible zones, faster simulated time). |
| `-v, --verbose` | Prints every Lua source that is added to the build and dumps the detected media files. |

## Testing

The `test/` directory contains unit tests for both the compiler and the media packer.

```bash
python -m unittest discover -s test -v
```

The tests exercise the compiler end-to-end (including the generated `cartridge.luac`) and verify the binary layout of the media table, so they are a good regression suite after touching `compiler.py` or `media.py`.

## Tips

- The compiler uses `tmpdir=/tmp/wigmake` for intermediate files. Make sure the directory is writable when running inside a restricted environment.
- If `luac` is missing, build it from `lua-5.1.5` (`make linux`) or point `--luac-path` at an existing Lua 5.1 build.
- To inspect failures inside Lua code, rerun the command with `--verbose` so uncaught exceptions propagate instead of being masked by the CLI wrapper.

