# Tony Hawk's Pro Skater 4 (PAL French SLES-03956 and English SLES-03954, NTSC American SLUS-01485): self-compile setup host on the kit framework.
# The game C comes from the player's own disc (psxrecomp_cli.py generate) and is never committed.
cmake_minimum_required(VERSION 3.20)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Path to psxrecomp")
if(NOT EXISTS "${PSXRECOMP_ROOT}/runtime/runtime.cmake")
    message(FATAL_ERROR "psxrecomp is missing. Run: git submodule update --init --recursive")
endif()

project(Tony_Hawk_s_Pro_Skater_4 LANGUAGES C CXX)

set(PSX_SETUP_WIZARD ON CACHE BOOL
    "First-run setup wizard + Generate & rebuild in the launcher" FORCE)
# Without this the launcher does not make an HD pack: the switch goes on and nothing happens. Every mod preparer of the game must do without
# window, OpenGL and main-thread services.
set(PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE ON CACHE BOOL
    "Run mod preparation on the launcher's worker, with progress" FORCE)
include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# A program for players leaves out the engine's diagnostic recorders: they read the video memory back at each field and fill up to 600 MB (rule C50).
# Set after runtime.cmake, whose release mode wants every BIOS translated already, which a setup kit cannot have. For development: -DPSX_BUILD_MODE=quick.
if(NOT PSX_BUILD_MODE AND NOT PSX_DEBUG_TOOLS)
    set(PSX_BUILD_MODE release)
endif()

# Three programs from one project, one per edition of the disc: French (game.toml), English and American (their config is named after its program,
# which is how the runtime finds it). They share the build folder, the settings and the saves: psxrecomp docs/config_schema.md, "Several programs in one set".
# A player owns one disc: a program whose disc was not read is left out of the build (PSXRECOMP_REQUIRE_GAME_C). With no C at all, both stay, and
# the framework's own error says what is missing. Same way as the Resident Evil 2 project's.
file(GLOB _thps4_read "${CMAKE_CURRENT_SOURCE_DIR}/generated*/*_dispatch.c")
# thps4_program(<edition> <number> <config> <boot program>): everything else follows from these four. Number 1 writes to generated/, n to generated-disc<n>/.
function(thps4_program edition number config boot)
    set(exe "Tony_Hawk_s_Pro_Skater_4_${edition}")
    set(target psx-runtime)
    set(out generated)
    set(recipe aot/overlays.json)
    if(number GREATER 1)
        string(TOLOWER "psx-runtime-${edition}" target)
        set(out "generated-disc${number}")
        set(recipe "aot/overlays-disc${number}.json")
    endif()
    if(PSXRECOMP_REQUIRE_GAME_C AND _thps4_read AND NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${out}/${boot}_dispatch.c")
        message(STATUS "Tony Hawk's Pro Skater 4: ${exe} is left out, its disc was not read yet")
        return()
    endif()
    # Code that the game loads later (overlays) is translated ahead of time when the recipe lists it.
    set(_overlays)
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${recipe}")
        set(_overlays GAME_OVERLAY_PROFILE "${CMAKE_CURRENT_SOURCE_DIR}/${recipe}" GAME_OVERLAY_STATIC_C "${CMAKE_CURRENT_SOURCE_DIR}/${out}/overlays_static.c")
    endif()
    psxrecomp_add_game_runtime(${target}
        PRELOADED_MODS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/mods/preloaded"
        ENABLE_SETUP_WIZARD
        TCP_DEBUG_RELEASE       # opens no port by itself: only PSX_DEBUG_SERVER=1 or the TCP Debug Server mod, for the tests of a kit
        WINDOW_TITLE "Tony Hawk's Pro Skater 4 - ${edition}"
        EXE_NAME "${exe}"
        DEFAULT_GAME_CONFIG_PATH "${config}"
        MAX_PLAYERS 2
        APP_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/psxrecomp.ico"
        # The overlay entries must stay before CODEGEN_SETUP_SOURCES (multi-value).
        ${_overlays}
        GEN_MARKER "${out}/${boot}_dispatch.c"
        GEN_FULL_GLOB "${out}/${boot}_full_*.c"
        CODEGEN_SETUP_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/codegen_setup.c"
    )
    target_sources(${target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/thps4_hd_textures.cpp"
        "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/thps4_widescreen.c")
    # what codegen_setup.c has to know of this edition
    target_compile_definitions(${target} PRIVATE "THPS4_EDITION=\"${edition}\"" "THPS4_CONFIG=\"${config}\"" "THPS4_TARGET=\"${target}\""
        "THPS4_MARKER=\"${out}/${boot}_dispatch.c\"")
    foreach(_cfg ${config} game_options.toml)
        add_custom_command(TARGET ${target} POST_BUILD
            COMMAND ${CMAKE_COMMAND} -E copy_if_different
                "${CMAKE_CURRENT_SOURCE_DIR}/${_cfg}" "$<TARGET_FILE_DIR:${target}>/${_cfg}"
            VERBATIM)
    endforeach()
endfunction()

# HD Textures (thps4.hd-textures): made from the player's disc by tools/assets/thps4_hdpack.py, run with the Python that builds the game.
find_package(Python3 COMPONENTS Interpreter)
set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/thps4_hd_textures.cpp" PROPERTIES
    COMPILE_DEFINITIONS "THPS4_PYTHON=\"${Python3_EXECUTABLE}\";THPS4_SOURCE_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}\"")
# One line per disc. What else a new disc needs: NOTES.md, "To add a disc".
thps4_program(French 1 game.toml SLES_039.56)
thps4_program(English 2 Tony_Hawk_s_Pro_Skater_4_English.game.toml SLES_039.54)
thps4_program(American 3 Tony_Hawk_s_Pro_Skater_4_American.game.toml SLUS_014.85)
