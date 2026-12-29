# Tony Hawk's Pro Skater 4 (Europe (PAL)): notes

"Read" means read in the code or on the disc, "seen" means seen in the running game.

## Disc

- 1 track, no CD audio.
- Track 1: 747,338,592 bytes, MD5 70c4214031d95742b58c827cc093118e, SHA-1 276056e73dfd194cb2d84d0100fb8987f038a4d1, CRC-32 8688e706.
- Serial SLES-03956, volume SLES_03956. Program SLES_039.56: load 0x80010000, entry 0x800A7820, size 0xD5000.

## Two editions, two programs

- 1 = French, SLES-03956 (`game.toml`, `generated/`). 2 = English, SLES-03954 (`Tony_Hawk_s_Pro_Skater_4_English.game.toml`, `generated-disc2/`), one
  data track of 747,319,776 bytes, MD5 864c4033af70850fe1524e587ed21a56. `DISC=2` in front of a `tools/run` command takes the second one.
- Same bytes on both discs: films, COMPILED.XA, PAD.DAT, THPS4.JSP. Different: the program, CD.HED, CD.WAD.
- Both programs have 2,319 functions in the same order, 2,307 of the same shape. `tools/study/two_programs.py <A> <B> <address>` gives an address of
  one in the other, so what is found in one is not studied again. gp: 0x800D5F5C / 0x800D546C.

### To add a disc

1. `ISO/<edition>/` with the image; `probe_disc.py` gives `Tony_Hawk_s_Pro_Skater_4_<Edition>.game.toml` and `seeds/ghidra_funcs-disc<n>.txt`
   (`out_dir = "generated-disc<n>"`, `[prepare_disc] out_dir = "disc<n>"`, `program_discs = [n]`). `discs` and `disc_serials` list every disc in every config.
2. One line each: `CMakeLists.txt` (last lines), `tools/run/env.sh`, the addresses in `tools/run/thps4.py` (`tools/study/two_programs.py`), and a `[[target]]`
   in the manifests of `mods/preloaded/packages`.
3. Texts: README, `site/game.toml`, `packaging/release/START_HERE.txt`, the disc hint of `scripts/package_setup_kit.sh`.

The kit's packaging and its checks, git's ignore list, the HD tool and `tools/run/farm.sh` find a new disc by themselves. An HD pack serves every edition;
`tools/run/hd_count.py` says what it lacks on a new one. An American disc runs at 60 Hz: 50 is written in the texts, and the scripts wait in pictures.

### The American disc (third program since 0.2.0)

- SLUS-01485: one data track of 747,317,424 bytes, MD5 fd4f81cd5bdf3e1e4a08c0e54abc3754, SHA-1 4857b347c6aec4180311b8f1beafc281d34a254a. Program SLUS_014.85:
  load 0x80010000, entry 0x800A7030, size 0xD4800, gp 0x800D51B4.
- Same bytes as the English disc: every film, COMPILED.XA, PAD.DAT, THPS4.JSP. Different: the program, CD.HED, CD.WAD. CD.WAD holds the same 1,945 files in the
  same order; 29 differ: code modules, their relocations, the archives around them, and one picture font (b_65.fnt of the level choice).
- Texts in English with American spelling ("Cap color"), other memory card messages; saves are named BASLUS-01485, so no save goes from one edition to another.
  No other language found in the program; the screen was not looked at.
- 2,318 functions, 2,290 of the shape they have in the English edition. Addresses (English -> American): module list 0x800D5774 -> 0x800D54BC, skater
  0x800D8CBC -> 0x800D8954, VBlank counter 0x800D9070 -> 0x800D8D08, WaitVBlanks 0x800526FC -> 0x8005264C, name hash 0x80024D0C -> 0x80024D00.
- Run 2026-12-28 by script (`route_level.py`, `screens.py`): the menus in English, into College, no unknown dispatch in 4.2 million calls, no
  "will run interpreted" at the build. On a first run 11.8 % of the instructions were interpreted (overlays not yet seen).
- 30 minutes in College from the source build, Mac mini M4, real sound device at volume 0 (0.2.0, d3cbfc24): 60.00 VBlanks a second, slowest half
  minute 59.97, no sound gap, no unknown dispatch, 202 to 210 MB, 6.9 million instructions interpreted, all before the first half minute. HD pack:
  9,366 pictures (579 MB) in 194 s on the same Mac.
- 60 Hz: the same waits as in Europe (2 VBlanks in the main loop), so 30 new pictures a second where the European discs give 25. Counters of a second go from 25 to 30, delays
  from 416 / 208 / 624 to 500 / 250 / 750, the picture from 256 to 240 lines, with the texts placed for it.
- Copy protection: five words on the disc look like a write to debug register 3. They sit at the same places in the same files on all three discs, all in films, sound or
  picture data (the one of CD.WAD in member f706658a, which has no function end); no program has any. Chance, not code.

## Seen in the running game

- French, 2026-12-27, macOS (M1): logos, main menu, new career, level choice, College played for a few seconds, pause menu; texts in French; 0 unknown
  dispatches in 150 s.
- English, same day and machine: main menu and career menu, texts in English; 0 unknown dispatches in 150 s. Neither main menu offers a language.
- Module addresses seen: mainmenu, carsel and levelsel at 0x8010D848, playsel at 0x801EF964 (French); their bytes in memory are those of the disc after
  relocation, all of them. In play no module is loaded.
- Pointer to the skater: 0x800D9718 / 0x800D8CBC, 0 in the menus, set at the end of the loading, before "press X to play";
  in play its first words change all the time. VBlank counter: 0x800D9ACC / 0x800D9070, waited on by
  0x8005273C / 0x800526FC. Routes: `tools/run/route_level.py`.

- Frame step, English: 145 of 149 pictures at 2 VBlanks, two at 3, two at 1. Two minutes in College, MacBook Pro M1: 49.74 VBlanks a second, no gap in
  the sound, 78 MB.
- Between two pictures the game calls `VSync` about 1,460 times a second in a busy wait, and WaitVBlanks 24.9 times.
- Pause menu: continue, goals, list of gaps, volume, end the run. After the run: again, level choice, shop, replay, save the career, quit.
- Save: `route_end.py` types a name and saves; one item BESLES-03956N[DAG01, 1 block. `route_load.py` finds and loads it after a restart.
- Two players: greyed with one pad, free with two. Trick Attack, Graffiti, Horse, Tag, Free Skate; split screen. The pad library asks for a multitap in
  every poll (01 42 01), but no mode takes more than two players.

## Textures (compared with the uploads of the running game)

- Where they are and how they are stored: `tools/assets/thps4_textures.py`. All but 15 of 2,916 textures of models and bitmaps are the same on both discs.
- What the game changes on the way to the video memory: colour 0x7C1F becomes 0, the others get bit 15; when the hole of a model's texture is not entry 0,
  the two entries change places, in the palette and in the picture; a bitmap goes by whole rows of 4 bytes, the end filled with the hole's entry; a picture
  wider than 256 goes in pieces of 254 dots; the level choice puts its background in tiles of 64 x 64.
- Not found on the disc: the space of the menu font (16 x 8, made by the game, CRC 00c9f090; no draw takes it) and, on the start screen, its palette.
  `tools/run/hd_count.py` lists what a pack lacks, scene by scene.
- The "start screen 46 to 84 %" of the counts below and of `docs/hd-coverage.json` is not a missing picture (2026-12-29, sampled every 5 frames): the 150 draws without HD all come in
  the first 5 frames of the main menu; from then to the next screen 90,946 of 90,960 draws take HD. Later batches come the same way, when a new screen
  or place appears.

- Count of 2026-12-28 (first full pack, 8,848 pictures, 510 MB, 429 s on the M1), 4x: main menu, choice of skater, loading, College and pause 99.9 to 100 %
  of the textured draws with HD, choice of level 99.8 %, start screen 75 % (a small letter).
- Count of both discs, 2026-12-28, Mac mini M6, 4x, the kit's code, each disc with the pack made from that disc (French 8,848 pictures, English 9,484):
  every scene 99.7 to 100 %, except the start screen (French 84 %, English 63 %: one small letter the game writes while it runs). The English disc with
  the French pack draws 69 to 99 %: its texts are other pictures. Table in `docs/hd-coverage.json`.
- Without the index pictures (pass 1 only), the French menus draw 96 to 98 % with HD: the game gives a few palettes that are not on the disc.

## Sound

- The music comes from COMPILED.XA (file 1, channels 0 to 7). In College the game sets the CD drive to 75 of 128 (-4.6 dB); what the port receives is the
  disc's signal (likeness 1.0000) and leaves at the level the game sets: disc -14.14 dB, received -18.78 dB, chip output and speakers within 0.05 dB of
  voices + music x volumes (`tools/run/music.py`, then `tools/run/music_check.py logs/music ISO/*.bin`; needs `build.sh measure`).
- Sound gaps are measured on the computer's own device (`SOUND=real`, volume 0). The stand-in device of the tests (dummy) can read 1 % fast, more than
  the port corrects for (0.5 %): it then shows a gap about every 22 s that no player hears.
- Linux, 2026-12-28, the kit of 4fb72fc in a container on a Mac mini M4: setup, build, launcher (disc verified, OpenBIOS), then the game's opening films
  to frame 6238; 99.99 % of the game's instructions native. No level played on Linux.
- 30 minutes in College from the kit of 4fb72fc, installed as a new player, Mac mini M4: 49.75 VBlanks a second (slowest half minute 49.73), no sound gap
  in the 30 minutes (5 while starting, before the level), 0 unknown dispatches, about 0.2 GB. An earlier run on a Mac mini M6 loaded with other builds
  (load 33, the kit of 8740c13, same game code) had one gap after 25 minutes.
- With the HD textures at 4x, Mac mini M4, 5 minutes in College: no gap, 49.75 VBlanks a second, about 0.9 GB (0.2 GB without).

## 16:9 (seen 2026-12-28, College, 4x; the seven other levels 2026-12-29)

`mods/plugins/thps4_widescreen.c` and `[widescreen]` in both game.toml: the street is filled to both sides, no hole seen in three pictures, the skater keeps
its proportions. Title and loading keep 4:3 with black sides.
- Texts and score keep their shape with `auto_ui_squash = true`, `auto_ui_anchor = "in_place"` (as in Crash Bash); the engine
  narrows axis-aligned pieces only, each run about its own centre. Seen 2026-12-28 on a Mac mini M6, 4x, with `tools/run/hud.py`.
- The slanted tip of the two score panels (semi-transparent flat quad, op 2A, colour 0x0A0A0A, x 142..150 and 420..426) is not inside its panel, so
  the engine leaves it where it was. The plugin finds the two shapes in the drawing lists at each picture, moves them (x + 40 left, - 31 right) and tags them
  to the screen's edge with `psx_mod_anchor_hud_primitive`, so the engine's own squash lands them against the narrowed panel. No function hook, so nothing
  is generated again. Seen on the American and French discs, 2026-12-28.
- Left: the lines of on-screen tips are centred one by one.
- 2026-12-29 (`work/wide040.sh`, 30 s of `route_levels.py` in each level after College, French disc): the sides are filled everywhere, no unknown
  dispatch. One picture in the Sewers has two flat black shapes at the left edge; four views compared from one save state did not show them.
  One picture of the Shipyard from the same run (`remote/wide040/4-020-skate-4.png`) has one at the left edge too.

## Code

- `CD.HED` / `CD.WAD` hold 1,737 files (hash, offset, size). No other file of the disc holds code (`tools/study/scan_code.py`).
- **17 relocatable modules** in `CD.WAD`, `<name>.bin` + `<name>.rel`, 2 of them inside `.pre` archives (`tools/study/modules.py`). Read: the
  loader is 0x80024D80, the relocation 0x80025088, with the same word kinds as the engine's "counted" ones. They are the menus (mainmenu, playsel,
  levelsel, cresel, creedit, cresave, statedit, tricksel, multisel, handicap, options, ...) and are placed on the heap, so the address has to be
  seen in the running game: list of the live modules from 0x800D6254, printed by `modules.py <ram dump>`.
- Copy protection: no LibCrypt key read found. The program and the 17 modules never move COP0 register 3; the program has five COP0 moves, none of
  them to a debug register. What the running game does is said below once seen.
- The program does not read the BIOS region letter (0xBFC7FF52).
- `VSync` is 0x800A87D4; the calls at 0x8008008C to 0x800802FC belong to the film player. Frame step in the first level, standing or pushing: 2 VBlanks a picture, 149 of 149 (French).
- They are compiled while the game runs: 170 million interpreted instructions in the first 150 s run, 4.7 million in the next 117 s one. Translating
  them ahead needs a small addition to the framework (each image and its relocations are two extents of CD.WAD).
- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x800E5000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Levels (French disc)

- Level table at 0x800BC3AC, 104 bytes a level, +40 = goal points needed: College, San Francisco, Alcatraz, the Sewers, Shipyard, Kona, London, the
  kitchen (shown as "Secret" on the choice), then 8 = your own park.
- The level choice (module levelsel) opens a level from the careers on the memory card; a word at 0x800D958C that is not 0 opens them all. Only the
  tests write it (`thps4.unlock_levels`). The level highlighted on the choice is at 0x800DAC38.
- `tools/run/route_levels.py <n>` skates 30 s in one level; with GAME_HD it counts the HD share there.

- Count of 2026-12-28 with 0.3.0 (`work/hd030.sh`, packs made again): every one of the seven levels after College at 99.9 to 100 % of the textured draws.

## The two editors (French disc, 2026-12-29, by `tools/run/menus.py` from the main menu)

- Create a skater (UP UP UP CROSS): the card, the looks, the points, the tricks, the board, then "save the player" to the memory card. After a restart
  the skater is in the list, with what was changed.
- Park editor (UP UP CROSS): L1/L2 the families of pieces, R1/R2 the pieces, CROSS places; START opens the menu. A park with a placed piece, saved,
  loaded after a restart, then skated in its test run.
- With HD Textures, 100.0 % of the textured draws in both editors and in the test run. No unknown dispatch.
- The list of files to save calls its new entry "--AUCUNE CARTE--" while 15 blocks are free: the save works. Not compared with a console.

## Index pictures keep pass 1 (decided 2026-12-29)

Pass 2 on them works (hdtool b2d3470: 40 drawings, distance to a real pass 2 from 3.68 with pass 1 to 2.36), and was not taken: on the same frames of ten
places (menus, both editors, four levels, the pause), 0.00 % of the screen's dots differ in menus and editors, 0.01 to 0.91 % in levels, not seen even
enlarged, and the French pack took 547 s instead of 181 s on a Mac mini M4. The AI on the index numbers as grey does not work (19.7 against 3.92).
Comparing two packs: `tools/run/compare_packs.py`, one save state reloaded for each pack, `PSX_X_DEBUG_PAUSE=1`; without it the game moves between the two shots.

## Dithering (0.4.0)

`[video] dithering = "fine"` in the three game.toml. "off" shows colour steps on the dark floor of the Sewers; "on" (the engine's default, so 0.3.0) lays a dot
grain over streets and walls. A player's own choice in `settings.toml` wins.

## Career objectives (French disc, 2026-12-29, by `tools/run/career.py college|second|check`)

- "Score débutant" finished in College, then in San Francisco, the card saved after each; loaded in a new start, the level choice shows "1 objectif sur
  28" for both levels and 2 objective points, and San Francisco's list names it (one "VERROUILLÉ" line fewer than before it was done).
- Test writes: the score (skater + 0x168), the level-open flag (San Francisco asks for 10 points, College gave 1) and the skater's place on the icon.
- The skater is found by the pointer at 0x800D9718, his place at +4 (three words, /4096); a write there moves him.
- Objective icons are objects in memory: a model number at +0 (College 0x17b, San Francisco 0x86), 0x1001 at +8, the position at +16. San Francisco
  has 20 with that number, pickups among them. The prompt "APPUIE SUR ○" comes as he passes through the icon, up to 2 s after he is placed, and does
  not stay: press CIRCLE several times.
- A trick that does not land counts nothing, so the script tries four after it wrote the score.

## Films

- 21 films on each disc: the four of the start (`ACTIV`, `LOGO`, `VVLOGO`, `INTRO`) and 17 skaters' films in `X/`, locked until the career earns them.
- The French program's film table is at 0x800C54AC, 36 bytes an entry: file name, a second name, width 320 and flags, frame count and height 240, and
  the player's settings. Entries 0 to 3 are the films of the start, 4 to 15 name level films that are not on the disc, 16 to 32 the skaters' films.
- `tools/run/films.py` copies four locked entries over the four of the start before the game plays them, so the game's own player runs them.

## Update and kits (0.4.0, 2026-12-29)

- The public 0.3.0 kit installed on a Mac mini M4, its HD pack made (8,848 pictures, both passes, 190 s), a career saved, a save state, a setting; then
  the 0.4.0 kit (f72ac16) over it and Generate & rebuild (66 s): memory cards, save state, settings and mods byte for byte the same, the pack not made
  again, the old state and career loaded. With the new engine, 368,882 of 368,952 textured draws in HD in 10 s of College; composed textures: 0 a second.
- A fresh install of 0.4.0 built in 121 s and reached College.
- 5 minutes in College from the updated install with HD, real sound device at volume 0: 49.74 VBlanks a second (slowest half minute 49.74), 0 sound
  gaps, 298 s of sound, 0 unknown dispatches, about 0.9 GB.
- GitHub had no Mac runner for this kit: the Mac kit was built with `shared/mac_kit.sh`; Windows and Linux came from Setup kit run 52573920880.
- Script of the update: `work/newkit/update040.sh`. A test that starts the program with `--no-launcher` gets no HD pack made: make it with the kit's
  `tools/assets/thps4_hdpack.py`, as the launcher does.

## Windows (2026-12-29)

- Built from the public 0.3.0 kit on a real Windows 11 PC (Core i5-6500, Intel HD Graphics 530) with `shared/win_build.sh` (generate 100 s, build 374 s,
  French disc), then the start of College played by `shared/win_play.sh`. Speed and sound not measured.

## Update and kits (0.3.0, 2026-12-28)

- 0.2.0 (kit built from its tag) installed on a Mac mini M4, career saved, save state, a setting, then the 0.3.0 kit (0d28e85) over it and Generate &
  rebuild: memory cards, save state, settings and mods byte for byte the same, the old state and career loaded. A fresh install reached College.
- 30 minutes in College from that installed kit, Mac mini M6 (other jobs running, load 7 to 29), real sound device at volume 0: 49.75 VBlanks a second
  (slowest half minute 49.70), 0 sound gaps, 0 dropped, 0 unknown dispatches, 0.15 to 0.2 GB.
- GitHub had no Mac runner for this kit (twice): the Mac kit was built with `shared/mac_kit.sh`; Windows and Linux came from Setup kit run 52376188530.

## Update and kits (0.2.0, 2026-12-28)

- The 0.1.0 kit installed on a Mac mini M4 and played (career saved, save state in slot 1), then the 0.2.0 zip over the folder: the wizard says it holds
  0.1.0, "Generate & rebuild" took 60 s, memory cards, save state and `settings.toml` were byte for byte the same, the old state loaded and the skater
  moved, the career was listed and loaded (`tools/run/player.sh`, modes setup / play / state / reload).
- The same zip into an empty folder, the American disc (C80): built in 115 s, into College, 0 unknown dispatches of 4.18 million.
- The save states are in `saves/openbios/`, named after the entry address of the program: one program does not read another's.
- Known: building the three programs of a kit side by side can fail once on macOS ("Error copying file ... build-ci/assets/img/"): the asset staging of
  the three link steps runs at the same time. Running the build again completes it; a player builds one program only and is not concerned. A link job
  pool of 1 in `CMakeLists.txt` would end it.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4385. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh thps4-gen tools/run/generate.sh
tools/heavy_lock.sh thps4-build tools/run/build.sh
tools/heavy_lock.sh thps4-first tools/run/run.sh build-release tools/run/first_run.py
```
