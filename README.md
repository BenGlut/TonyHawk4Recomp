# Tony Hawk's Pro Skater 4 Recompiled

Tony Hawk's Pro Skater 4 for the PlayStation (PAL, French disc SLES-03956 or English disc SLES-03954), translated to native code for macOS, Windows and Linux with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Early work: there is nothing to download, and little was played yet.** [NOTES.md](NOTES.md) says what is known.

You need your own copy of the game. No code, picture or sound from the disc is stored here: the game is built on your computer from your
own disc image, a `.cue` file with its `.bin` file.

## Build from source (not tested yet)

```bash
git clone --recursive <this repository>
# French disc
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --target psx-runtime --project-root . --build-dir build-release --exe-basename Tony_Hawk_s_Pro_Skater_4_French
# English disc
python3 psxrecomp/psxrecomp_cli.py generate --config Tony_Hawk_s_Pro_Skater_4_English.game.toml --project-root . --disc "path/to/your disc.cue"
python3 psxrecomp/psxrecomp_cli.py rebuild --config Tony_Hawk_s_Pro_Skater_4_English.game.toml --target psx-runtime-english --project-root . --build-dir build-release --exe-basename Tony_Hawk_s_Pro_Skater_4_English
```

It needs a C and C++ compiler, CMake, Ninja and Python 3.11 or newer.

Unofficial fan project. Tony Hawk's Pro Skater 4 belongs to its owners. Licence: [LICENSE](LICENSE).
