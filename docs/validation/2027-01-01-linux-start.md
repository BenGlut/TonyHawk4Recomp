# Linux startup validation — 1 January 2027

The public v0.4.0 Linux kit compiled and started on Ubuntu 24.04.5 x86_64 using the French program and matching French disc (SLES-03956).

## Kit identity

- Release: [v0.4.0](https://github.com/BenGlut/TonyHawk4Recomp/releases/tag/v0.4.0).
- Archive: `TonyHawk4Recomp-0.4.0-linux-x64.zip`, 73,471,203 bytes.
- SHA-256: `55c9a87a4e92813967e340e11800f92a9d0ee585f8c92005fc32592b07400fe0`.
- The archive matched the public release asset digest; its bytes were unchanged.
- Tested program: `Tony_Hawk_s_Pro_Skater_4_French`.

## Result and interpretation

The documented Linux dependencies and setup libraries passed their checks. **Generate & rebuild** completed the build after 531 seconds and relaunched automatically. The game reached frame counter 6238, compiled six code files during execution, and the test exited with status 0. The returned pictures were visually reviewed: the Neversoft intro and skateboard video were actual game output.

An earlier trial selected the American program automatically despite using the French disc. Disc verification rejected that mismatch before compilation. Selecting the French program explicitly, as the README requires, corrected the trial; no game, kit or engine change was required. An earlier click also missed **Generate & rebuild**; its corrected position was checked in the setup picture.

## Limits

This establishes compilation and startup for the tested French program and disc only. Interactive play, frame rate, sound, HD textures, saves and settings were not tested on Linux. No new release was needed. The American and English programs were not tested in this Linux trial.
