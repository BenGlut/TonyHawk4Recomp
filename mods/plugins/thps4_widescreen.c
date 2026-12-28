/* 16:9: asks the engine for a wider picture. How the sides are filled is set in game.toml, [widescreen]. Off unless the player turns the
 * mod on. */
#include "mod_plugins.h"

static void activate(void) { (void)psx_mod_set_fixed_display_aspect(16, 9); }

/* The slanted tips of the two score panels. The engine narrows each panel about its own centre (auto_ui_squash) but leaves its tip where it was:
 * the tip is a small slanted quad that touches the panel without being inside it. At each picture the tips are found in the drawing lists (flat,
 * semi-transparent, colour 0A0A0A, these shapes), moved, and tagged to the screen's edge, so that the engine's squash about that edge lands them
 * against the narrowed panel: left panel, centre 120, edge 0: x + 40; right panel, centre 420, edge 512: x - 31. */
#define TIP_COLOUR 0x2A0A0A0Au
static const struct Tip { int x, moved, mid, width, height, edge; } TIPS[] = {
    {142, 182, 5, 8, 8, -1},      /* (142,y) (147,y+2) (142,y+8) (150,y+8) */
    {420, 389, 4, 6, 6, 1},       /* (420,y) (424,y+2) (420,y+6) (426,y+6) */
};

static void tips(void) {
    for (uint32_t a = 0x80080000u; a < 0x80200000u - 16u; a += 4u) {
        if (psx_mod_read_word(a) != TIP_COLOUR) continue;
        uint32_t v[4];
        for (int i = 0; i < 4; i++) v[i] = psx_mod_read_word(a + 4u + 4u * (uint32_t)i);
        const int x = (int16_t)v[0], y = (int16_t)(v[0] >> 16);
        for (unsigned k = 0; k < sizeof TIPS / sizeof *TIPS; k++) {
            const struct Tip* t = &TIPS[k];
            if (x != t->x && x != t->moved) continue;
            if ((int16_t)v[1] != x + t->mid || (int16_t)v[2] != x || (int16_t)v[3] != x + t->width) continue;
            if ((int16_t)(v[1] >> 16) != y + 2 || (int16_t)(v[2] >> 16) != y + t->height || (int16_t)(v[3] >> 16) != y + t->height) continue;
            if (x == t->x)
                for (int i = 0; i < 4; i++)
                    psx_mod_write_half(a + 4u + 4u * (uint32_t)i, (uint16_t)((int16_t)v[i] + (t->moved - t->x)));
            psx_mod_anchor_hud_primitive(a - 4u, t->edge);
            break;
        }
    }
}

PSX_MOD_CONSTRUCTOR(thps4_register_widescreen) {
    (void)psx_mod_register_activation_plugin("thps4.widescreen", activate);
    (void)psx_mod_register_vblank_plugin("thps4.widescreen", tips);
}
