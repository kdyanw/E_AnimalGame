"""
=============================================================================
PHASE 4 — The Timer
=============================================================================

What this phase adds:
    Each treat now has a time limit.  A coloured bar at the top of the HUD
    shrinks in real time, showing how long the bunny has left.  If the timer
    runs out, the score drops by 1 and the treat respawns.  If the score
    falls to -3 or lower the game ends in defeat.

New Pygame concepts introduced this phase:
    - pygame.time.get_ticks()  : milliseconds elapsed since pygame.init()
    - Scaled timer bar         : a rect whose width is proportional to the
                                 fraction of time remaining
    - Frame-independent timing : update state based on wall-clock time,
                                 not on how many frames have passed
    - Lose condition           : a "Game Over" screen symmetric to the win screen

Deliverable:
    A timer bar is visible on screen.  If the bunny doesn't reach the treat
    in time, the score drops.  Too many misses and the game ends in defeat.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 03: grid geometry, unchanged -----------------------
GRID_SIZE       = 5
TILE_SIZE       = 100
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE
FPS             = 30
WIN_SCORE       = 5

# HUD is now taller — it must hold both the score label and the timer bar.
HUD_HEIGHT    = 60
WINDOW_WIDTH  = GRID_PIXEL_SIZE
WINDOW_HEIGHT = GRID_PIXEL_SIZE + HUD_HEIGHT

# Timer settings
TIME_LIMIT_MS = 10_000   # 10 seconds per treat in milliseconds
LOSE_SCORE    = -3       # if score reaches this (or lower), game over

# --- Carried from Phase 03: color palette, extended with timer colors ------
COLOR_BG        = (210, 235, 200)
COLOR_TILE      = (230, 245, 220)
COLOR_GRID_LINE = (160, 200, 150)
COLOR_BUNNY     = (255, 255, 255)
COLOR_BUNNY_EYE = (80,  50,  30)
COLOR_TREAT     = (255, 140,   0)
COLOR_TREAT_TIP = (100, 180,  60)
COLOR_TEXT      = (60,   40,  20)
COLOR_WIN_BG    = (255, 240, 180)

# New: timer bar colors
COLOR_TIMER_BG   = (180, 180, 180)   # grey background track
COLOR_TIMER_GOOD = (80,  200, 100)   # green — plenty of time left
COLOR_TIMER_WARN = (255, 200,  40)   # yellow — getting close
COLOR_TIMER_LOW  = (220,  60,  40)   # red — almost out of time
COLOR_LOSE_BG    = (255, 200, 200)   # pink tint for the game-over screen

# Timer bar geometry (sits in the HUD above the grid)
TIMER_BAR_X      = 10
TIMER_BAR_Y      = 34
TIMER_BAR_WIDTH  = WINDOW_WIDTH - 20
TIMER_BAR_HEIGHT = 14


# ---------------------------------------------------------------------------
# Helpers carried from Phase 03 (unchanged)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2,
            HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2)

def draw_grid(surface):
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            pygame.draw.rect(surface, COLOR_TILE,
                             pygame.Rect(col * TILE_SIZE,
                                         HUD_HEIGHT + row * TILE_SIZE,
                                         TILE_SIZE, TILE_SIZE))
    for i in range(GRID_SIZE + 1):
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_SIZE, y))
        x = i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, HUD_HEIGHT), (x, HUD_HEIGHT + GRID_PIXEL_SIZE))

def make_bunny():
    return {"col": GRID_SIZE // 2, "row": GRID_SIZE // 2}

def draw_bunny(surface, bunny):
    cx, cy = tile_center(bunny["col"], bunny["row"])
    radius = TILE_SIZE // 2 - 8
    pygame.draw.circle(surface, COLOR_BUNNY, (cx, cy), radius)
    off = radius // 3
    er  = max(3, radius // 8)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - off, cy - off), er)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + off, cy - off), er)

def move_bunny(bunny, dcol, drow):
    nc, nr = bunny["col"] + dcol, bunny["row"] + drow
    if 0 <= nc < GRID_SIZE and 0 <= nr < GRID_SIZE:
        bunny["col"], bunny["row"] = nc, nr

def spawn_treat(exclude_positions):
    while True:
        col = random.randint(0, GRID_SIZE - 1)
        row = random.randint(0, GRID_SIZE - 1)
        if (col, row) not in exclude_positions:
            return {"col": col, "row": row}

def draw_treat(surface, treat):
    cx, cy = tile_center(treat["col"], treat["row"])
    size = TILE_SIZE // 4
    pygame.draw.polygon(surface, COLOR_TREAT,
                        [(cx, cy - size), (cx + size, cy),
                         (cx, cy + size), (cx - size, cy)])
    pygame.draw.rect(surface, COLOR_TREAT_TIP,
                     pygame.Rect(cx - size // 3, cy - size - 8, size * 2 // 3, 8))


# ---------------------------------------------------------------------------
# HUD — now includes both the score label and the timer bar
# ---------------------------------------------------------------------------

def draw_hud(surface, font, score, elapsed_ms):
    """
    Renders the score text and the shrinking timer bar.

    elapsed_ms: how many milliseconds have passed since the current treat
                was spawned.  We use this to calculate what fraction of
                TIME_LIMIT_MS has been used, and draw the bar proportionally.

    Timer bar colour logic:
        Green  → more than 50 % remaining
        Yellow → 25 – 50 % remaining
        Red    → less than 25 % remaining
        This gives the player an at-a-glance sense of urgency without
        having to read a number.
    """
    # Score text
    score_surf = font.render(f"Score: {score}  (need {WIN_SCORE})", True, COLOR_TEXT)
    surface.blit(score_surf, (10, 8))

    # Fraction of time remaining (clamped to [0, 1])
    fraction_remaining = max(0.0, 1.0 - elapsed_ms / TIME_LIMIT_MS)

    # Background track (always full width, grey)
    pygame.draw.rect(surface, COLOR_TIMER_BG,
                     pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y,
                                 TIMER_BAR_WIDTH, TIMER_BAR_HEIGHT))

    # Foreground fill (shrinks from right as time runs out)
    if fraction_remaining > 0:
        fill_width = int(TIMER_BAR_WIDTH * fraction_remaining)

        # Pick a color that transitions from green → yellow → red
        if fraction_remaining > 0.5:
            bar_color = COLOR_TIMER_GOOD
        elif fraction_remaining > 0.25:
            bar_color = COLOR_TIMER_WARN
        else:
            bar_color = COLOR_TIMER_LOW

        pygame.draw.rect(surface, bar_color,
                         pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y,
                                     fill_width, TIMER_BAR_HEIGHT))


# ---------------------------------------------------------------------------
# End screens (win / lose) — carried from Phase 03, generalised to handle both
# ---------------------------------------------------------------------------

def draw_end_screen(surface, font_big, font_small, won):
    """
    Draws either a "You Win!" or "Game Over!" overlay, then blocks until
    the player acknowledges.

    --- From Phase 03: draw_win_screen() pattern; extended to handle both
        outcomes by accepting a `won` boolean. ---
    """
    bg   = COLOR_WIN_BG if won else COLOR_LOSE_BG
    msg  = "You Win! 🥕"  if won else "Game Over! 😢"
    surface.fill(bg)

    big_surf   = font_big.render(msg, True, COLOR_TEXT)
    small_surf = font_small.render("Press any key to play again", True, COLOR_TEXT)

    w, h = surface.get_size()
    surface.blit(big_surf,   big_surf.get_rect(center=(w // 2, h // 2 - 30)))
    surface.blit(small_surf, small_surf.get_rect(center=(w // 2, h // 2 + 20)))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 03: init, window, fonts, clock ----------------
    pygame.init()
    screen     = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock      = pygame.time.Clock()
    font_small = pygame.font.SysFont(None, 28)
    font_big   = pygame.font.SysFont(None, 56)

    while True:   # outer loop restarts the game after win/lose
        bunny        = make_bunny()
        treat        = spawn_treat({(bunny["col"], bunny["row"])})
        score        = 0

        # pygame.time.get_ticks() returns milliseconds since pygame.init().
        # We record when the current treat spawned so we can measure how
        # much time has elapsed each frame.
        treat_spawn_time = pygame.time.get_ticks()

        game_over = False
        won       = False

        running = True
        while running:
            now        = pygame.time.get_ticks()
            elapsed_ms = now - treat_spawn_time

            # ---------------------------------------------------------------
            # Timer expiry — check BEFORE processing events so a frame-
            # perfect key press on the final frame doesn't get a free pass.
            # ---------------------------------------------------------------
            if elapsed_ms >= TIME_LIMIT_MS:
                score -= 1
                treat = spawn_treat({(bunny["col"], bunny["row"])})
                treat_spawn_time = pygame.time.get_ticks()

                if score <= LOSE_SCORE:
                    game_over = True
                    running   = False

            # ---------------------------------------------------------------
            # Events
            # ---------------------------------------------------------------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.KEYDOWN:
                    # --- Carried from Phase 03: WASD + collision -----------
                    if   event.key == pygame.K_w: move_bunny(bunny, 0, -1)
                    elif event.key == pygame.K_s: move_bunny(bunny, 0, +1)
                    elif event.key == pygame.K_a: move_bunny(bunny, -1, 0)
                    elif event.key == pygame.K_d: move_bunny(bunny, +1, 0)

                    if bunny["col"] == treat["col"] and bunny["row"] == treat["row"]:
                        score += 1
                        if score >= WIN_SCORE:
                            won     = True
                            running = False
                        else:
                            treat = spawn_treat({(bunny["col"], bunny["row"])})
                            # Reset the timer each time a new treat spawns
                            treat_spawn_time = pygame.time.get_ticks()

            # ---------------------------------------------------------------
            # Draw
            # ---------------------------------------------------------------
            if running:
                # Re-sample elapsed_ms after event processing (a key press
                # may have just reset treat_spawn_time, so we recalculate).
                elapsed_ms = pygame.time.get_ticks() - treat_spawn_time

                screen.fill(COLOR_BG)
                draw_grid(screen)
                draw_treat(screen, treat)
                draw_bunny(screen, bunny)
                draw_hud(screen, font_small, score, elapsed_ms)
                pygame.display.flip()

            clock.tick(FPS)

        # Show win or lose screen, then restart
        draw_end_screen(screen, font_big, font_small, won)


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 5 — Obstacles
# =============================================================================
# Next we'll add:
#   - A set of (col, row) obstacle positions defined at game start
#   - is_blocked() helper used by both movement and treat spawning
#   - Obstacle tiles drawn in a distinct color/style
#   - Movement validation: bunny cannot enter an obstacle tile
#   - Treat spawn validation: treat cannot appear on an obstacle
# =============================================================================
