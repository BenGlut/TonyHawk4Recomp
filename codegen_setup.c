/* Title config for psxrecomp/host/psxrecomp_codegen_host.
 * Wired only when the build opts into -DPSX_SETUP_WIZARD=ON. */

#include "codegen_setup.h"

#include "psxrecomp_codegen_host.h"

/* Two programs, one per edition of the disc (CMakeLists.txt): codegen_setup_english.c sets THPS4_DISC to 2 and includes this file. */
#ifndef THPS4_DISC
#define THPS4_DISC 1
#endif

static const PsxrecompCodegenHostConfig kCodegenConfig = {
#if THPS4_DISC == 2
    .display_name = "Tony Hawk's Pro Skater 4 - English",
    .seed_cfg_relpath = "Tony_Hawk_s_Pro_Skater_4_English.game.toml",
    .game_toml_relpath = "Tony_Hawk_s_Pro_Skater_4_English.game.toml",
    .gen_marker_relpath = "generated-disc2/SLES_039.54_dispatch.c",
    .cmake_target = "psx-runtime-english",
    .exe_basename = "Tony_Hawk_s_Pro_Skater_4_English",
#else
    .display_name = "Tony Hawk's Pro Skater 4 - French",
    .seed_cfg_relpath = "game.toml",
    .game_toml_relpath = "game.toml",
    .gen_marker_relpath = "generated/SLES_039.56_dispatch.c",
    .cmake_target = "psx-runtime",
    .exe_basename = "Tony_Hawk_s_Pro_Skater_4_French",
#endif
    .project_root_env = "TONY_HAWK_S_PRO_SKATER_4_PROJECT_ROOT",
    .build_dir_env = "TONY_HAWK_S_PRO_SKATER_4_BUILD_DIR",
    .force_setup_env = "TONY_HAWK_S_PRO_SKATER_4_FORCE_SETUP",
    .psxrecomp_cli_relpath = "psxrecomp/psxrecomp_cli.py",
    .build_dir_name = "build-release",
    .prepare_note =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then cmake --build. The product lives under "
        "build-release/; reopening this setup exe forwards there.",
    .prepare_note_windows =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C, then quits and rebuilds via a helper. Afterward, "
        "this setup exe forwards to build-release/ (bios, mods, settings).",
    .prepare_note_no_cmake =
        "Uses your legal disc with the local psxrecomp SDK to generate "
        "BIOS + game C. Rebuild into build-release/, then relaunch this "
        "setup exe (it forwards to the product build).",
};

void psx_game_codegen_setup_apply(RecompLauncherCGameInfo* gi) {
    psxrecomp_codegen_host_apply(gi, &kCodegenConfig);
}

void psx_game_codegen_relaunch_or_exit(const char* disc_path) {
    psxrecomp_codegen_host_relaunch_or_exit(disc_path);
}

void psx_game_codegen_forward_if_built(int argc, char** argv) {
    psxrecomp_codegen_host_forward_if_built(&kCodegenConfig, argc, argv);
}

