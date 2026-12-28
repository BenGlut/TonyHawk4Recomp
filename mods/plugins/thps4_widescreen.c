/* 16:9: asks the engine for a wider picture. How the sides are filled is set in game.toml, [widescreen]. Off unless the player turns the
 * mod on. */
#include "mod_plugins.h"

static void activate(void) { (void)psx_mod_set_fixed_display_aspect(16, 9); }

PSX_MOD_CONSTRUCTOR(thps4_register_widescreen) { (void)psx_mod_register_activation_plugin("thps4.widescreen", activate); }
