"""
=============================================================================
PHASE 3 — The Treat: Spawning and Collection
=============================================================================

What this phase adds:
    A carrot-colored treat appears at a random tile.  When the bunny reaches
    the treat, the score increases by 1 and a new treat spawns somewhere
    else.  Reaching 5 points triggers a "You Win!" screen.  This phase
    completes the minimal playable game — Evie's original idea, now running
    in Pygame.

New Pygame concepts introduced this phase:
    - random.randint()            : picking a random grid position
    - Grid-based collision        : detecting overlap by comparing (col, row)
    - pygame.font.SysFont()       : loading a system font for text rendering
    - font.render()               : turning a string into a Surface
    - surface.blit()              : stamping one Surface onto another
    - Win condition + game-over   : transitioning to a "You Win!" state

Deliverable:
    The game is fully playable in its simplest form: bunny moves, reaches
    the treat, earns a point, treat respawns, 5 points = win.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 02: grid geometry, unchanged -----------------------
GRID_SIZE       = 5
TILE_SIZE       = 100
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE
HUD_HEIGHT      = 40     # expanded slightly to comfortably fit score text
WINDOW_WIDTH    = GRID_PIXEL_SIZE
WINDOW_HEIGHT   = GRID_PIXEL_SIZE + HUD_HEIGHT
FPS             = 30

WIN_SCORE = 5   # how many treats the bunny must collect to win

# --- Carried from Phase 02: color palette, extended with treat colors ------
COLOR_BG        = (210, 235, 200)
COLOR_TILE      = (230, 245, 220)
COLOR_GRID_LINE = (160, 200, 150)
COLOR_BUNNY     = (255, 255, 255)
COLOR_BUNNY_EYE = (80,  50,  30)

# New colors for the treat and UI text
COLOR_TREAT     = (255, 140,  0)    # carrot orange
COLOR_TREAT_TIP = (100, 180,  60)   # green carrot top
COLOR_TEXT      = (60,  40,  20)    # dark brown for HUD text
COLOR_WIN_BG    = (255, 240, 180)   # warm yellow for the win screen


# ---------------------------------------------------------------------------
# Helper: pixel coordinates (carried from Phase 02, unchanged)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    x = col * TILE_SIZE + TILE_SIZE // 2
    y = HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2
    return x, y


# ---------------------------------------------------------------------------
# Grid drawing (carried from Phase 02, unchanged)
# ---------------------------------------------------------------------------
def draw_grid(surface):
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            tile_rect = pygame.Rect(
                col * TILE_SIZE,
                HUD_HEIGHT + row * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE,
            )
            pygame.draw.rect(surface, COLOR_TILE, tile_rect)
    for i in range(GRID_SIZE + 1):
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_SIZE, y))
        x = i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, HUD_HEIGHT), (x, HUD_HEIGHT + GRID_PIXEL_SIZE))


# ---------------------------------------------------------------------------
# Bunny (carried from Phase 02, unchanged)
# ---------------------------------------------------------------------------
def make_bunny():
    return {"col": GRID_SIZE // 2, "row": GRID_SIZE // 2}

def draw_bunny(surface, bunny):
    cx, cy = tile_center(bunny["col"], bunny["row"])
    radius = TILE_SIZE // 2 - 8
    pygame.draw.circle(surface, COLOR_BUNNY, (cx, cy), radius)
    eye_offset_x = radius // 3
    eye_offset_y = radius // 3
    eye_radius    = max(3, radius // 8)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - eye_offset_x, cy - eye_offset_y), eye_radius)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + eye_offset_x, cy - eye_offset_y), eye_radius)

def move_bunny(bunny, dcol, drow):
    new_col = bunny["col"] + dcol
    new_row = bunny["row"] + drow
    if 0 <= new_col < GRID_SIZE and 0 <= new_row < GRID_SIZE:
        bunny["col"] = new_col
        bunny["row"] = new_row


# ---------------------------------------------------------------------------
# Treat: state, spawning, and drawing
# ---------------------------------------------------------------------------

def spawn_treat(exclude_positions):
    """
    Picks a random grid tile that is NOT in `exclude_positions` and returns
    it as a {"col": c, "row": r} dictionary.

    Why exclude_positions?
        The treat must not appear on top of the bunny (or, in later phases,
        on an obstacle).  We pass a list/set of occupied positions so that
        spawn_treat() can keep trying until it finds an empty tile.

    random.randint(a, b)
        Returns a random integer N such that a <= N <= b (both ends
        inclusive).  Because our grid columns and rows go from 0 to
        GRID_SIZE-1, we use randint(0, GRID_SIZE - 1).
    """
    while True:
        col = random.randint(0, GRID_SIZE - 1)
        row = random.randint(0, GRID_SIZE - 1)
        if (col, row) not in exclude_positions:
            return {"col": col, "row": row}


def draw_treat(surface, treat):
    """
    Draws a small orange diamond with a green tip to represent a carrot.

    Why a diamond?
        Pygame's draw primitives are basic (rect, circle, line, polygon).
        A diamond (rotated square) drawn with pygame.draw.polygon() is the
        quickest way to produce a non-rectangular, non-circular shape that
        reads as a treat / jewel / carrot.

    pygame.draw.polygon(surface, color, points)
        Draws a filled polygon given a list of (x, y) vertex tuples.
    """
    cx, cy = tile_center(treat["col"], treat["row"])
    size = TILE_SIZE // 4   # half-width of the diamond

    # Four corners of a diamond centered on (cx, cy)
    diamond_points = [
        (cx,        cy - size),   # top
        (cx + size, cy),          # right
        (cx,        cy + size),   # bottom
        (cx - size, cy),          # left
    ]
    pygame.draw.polygon(surface, COLOR_TREAT, diamond_points)

    # Small green rectangle on top to suggest a carrot leaf
    leaf_rect = pygame.Rect(cx - size // 3, cy - size - 8, size * 2 // 3, 8)
    pygame.draw.rect(surface, COLOR_TREAT_TIP, leaf_rect)


# ---------------------------------------------------------------------------
# HUD: score display
# ---------------------------------------------------------------------------

def draw_hud(surface, font, score):
    """
    Renders the current score in the HUD strip above the grid.

    pygame.font.SysFont(name, size)
        Loads a font that the operating system already has installed.
        Passing None as the name uses the default Pygame font — guaranteed
        to exist on every platform.

    font.render(text, antialias, color)
        Returns a new Surface containing the rendered text.
        antialias=True smooths the edges; False gives a pixelated look.

    surface.blit(source_surface, dest_pos)
        Copies (stamps) source_surface onto surface at position dest_pos.
        This is the standard way to draw text or images in Pygame — you
        render to a temporary Surface, then blit it onto the screen.
    """
    score_surf = font.render(f"Score: {score} / {WIN_SCORE}", True, COLOR_TEXT)
    surface.blit(score_surf, (10, 10))


# ---------------------------------------------------------------------------
# Win screen
# ---------------------------------------------------------------------------

def draw_win_screen(surface, font_big, font_small):
    """
    Paints a simple "You Win!" overlay and waits for the player to press
    any key or close the window.

    This is our first example of a blocking sub-loop — a self-contained
    event loop that runs until the player acknowledges the message, then
    returns control to the caller (or in this case, exits the game).
    """
    surface.fill(COLOR_WIN_BG)

    win_surf = font_big.render("You Win! 🥕", True, (200, 80, 0))
    sub_surf = font_small.render("Press any key to play again", True, COLOR_TEXT)

    # Center each text surface on screen
    w, h = surface.get_size()
    surface.blit(win_surf,  win_surf.get_rect(center=(w // 2, h // 2 - 30)))
    surface.blit(sub_surf, sub_surf.get_rect(center=(w // 2, h // 2 + 20)))
    pygame.display.flip()

    # Wait for the player to press any key or close the window
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return   # any key → return so main() can restart


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 02: init, window, clock ------------------------
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock = pygame.time.Clock()

    # Fonts — created once and reused every frame.
    # Passing None uses Pygame's built-in font; it's not beautiful but it's
    # always available without needing any font files installed.
    font_small = pygame.font.SysFont(None, 28)
    font_big   = pygame.font.SysFont(None, 56)

    # -----------------------------------------------------------------------
    # Game loop — wrap the whole thing so we can restart after a win
    # -----------------------------------------------------------------------
    while True:
        # Reset state for a new game
        bunny = make_bunny()
        treat = spawn_treat(exclude_positions={(bunny["col"], bunny["row"])})
        score = 0

        running = True
        while running:
            # ---------------------------------------------------------------
            # Handle events
            # ---------------------------------------------------------------
            for event in pygame.event.get():
                # --- Carried from Phase 02: quit and WASD -------------------
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.KEYDOWN:
                    if   event.key == pygame.K_w: move_bunny(bunny, 0, -1)
                    elif event.key == pygame.K_s: move_bunny(bunny, 0, +1)
                    elif event.key == pygame.K_a: move_bunny(bunny, -1, 0)
                    elif event.key == pygame.K_d: move_bunny(bunny, +1, 0)

                    # -------------------------------------------------------
                    # Collision detection (new in Phase 3)
                    # -------------------------------------------------------
                    # "Collision" on a grid is simply a position equality
                    # check — no pixel-perfect overlap needed.  If the bunny
                    # landed on the treat's tile, the treat is collected.
                    if bunny["col"] == treat["col"] and bunny["row"] == treat["row"]:
                        score += 1

                        if score >= WIN_SCORE:
                            # Draw final state, show win screen, then restart
                            screen.fill(COLOR_BG)
                            draw_grid(screen)
                            draw_treat(screen, treat)
                            draw_bunny(screen, bunny)
                            draw_hud(screen, font_small, score)
                            pygame.display.flip()
                            draw_win_screen(screen, font_big, font_small)
                            running = False  # break inner loop → restart outer loop
                        else:
                            # Respawn treat somewhere the bunny isn't
                            treat = spawn_treat(
                                exclude_positions={(bunny["col"], bunny["row"])}
                            )

            # ---------------------------------------------------------------
            # Draw
            # ---------------------------------------------------------------
            if running:   # don't redraw if we're transitioning to win screen
                screen.fill(COLOR_BG)
                draw_grid(screen)
                draw_treat(screen, treat)
                draw_bunny(screen, bunny)   # bunny drawn on top of treat
                draw_hud(screen, font_small, score)
                pygame.display.flip()

            clock.tick(FPS)


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 4 — The Timer
# =============================================================================
# Next we'll add:
#   - A per-treat countdown using pygame.time.get_ticks()
#   - A visible shrinking timer bar drawn with pygame.draw.rect()
#   - Penalty mechanic: score drops by 1 when the timer expires
#   - Lose condition: score <= -3 triggers "Game Over!"
# =============================================================================
