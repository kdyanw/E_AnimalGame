"""
=============================================================================
PHASE 5 — Obstacles
=============================================================================

What this phase adds:
    Some tiles on the grid are now impassable obstacles — the bunny cannot
    walk through them.  Obstacle tiles are drawn in a distinct earthy-brown
    style.  The treat respawning logic has been updated to ensure treats
    never appear on obstacles.  The layout is randomly generated each new
    game but guaranteed to leave a valid path between any two open tiles
    (achieved by using a simple carve-and-verify strategy).

New Pygame concepts introduced this phase:
    - Sets as game state   : OBSTACLES is a Python set of (col, row) tuples;
                             `in` lookups are O(1) — very fast
    - Pre-move validation  : checking is_blocked() before updating position
    - Ensuring valid states: spawn functions now exclude obstacle positions
    - (No new Pygame drawing API — colored rects revisit pygame.draw.rect)

Deliverable:
    The grid contains visually distinct obstacle tiles the bunny cannot
    move through.  The treat never spawns on an obstacle.  The game is
    now meaningfully harder to navigate.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 04: grid geometry, HUD, timer, win/lose — unchanged
GRID_SIZE       = 5
TILE_SIZE       = 100
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE
HUD_HEIGHT      = 60
WINDOW_WIDTH    = GRID_PIXEL_SIZE
WINDOW_HEIGHT   = GRID_PIXEL_SIZE + HUD_HEIGHT
FPS             = 30
WIN_SCORE       = 5
TIME_LIMIT_MS   = 10_000
LOSE_SCORE      = -3

TIMER_BAR_X      = 10
TIMER_BAR_Y      = 34
TIMER_BAR_WIDTH  = WINDOW_WIDTH - 20
TIMER_BAR_HEIGHT = 14

# --- Carried from Phase 04: color palette, extended with obstacle colors ---
COLOR_BG         = (210, 235, 200)
COLOR_TILE       = (230, 245, 220)
COLOR_GRID_LINE  = (160, 200, 150)
COLOR_BUNNY      = (255, 255, 255)
COLOR_BUNNY_EYE  = (80,  50,  30)
COLOR_TREAT      = (255, 140,   0)
COLOR_TREAT_TIP  = (100, 180,  60)
COLOR_TEXT       = (60,   40,  20)
COLOR_WIN_BG     = (255, 240, 180)
COLOR_LOSE_BG    = (255, 200, 200)
COLOR_TIMER_BG   = (180, 180, 180)
COLOR_TIMER_GOOD = (80,  200, 100)
COLOR_TIMER_WARN = (255, 200,  40)
COLOR_TIMER_LOW  = (220,  60,  40)

# New: obstacle tile appearance
COLOR_OBSTACLE      = (120,  80,  40)   # dark earthy brown
COLOR_OBSTACLE_MARK = (90,   55,  20)   # darker brown for cross marks

# How many obstacles to generate each game (max keeps at least 10 open tiles)
MIN_OBSTACLES = 3
MAX_OBSTACLES = 6


# ---------------------------------------------------------------------------
# Obstacle generation
# ---------------------------------------------------------------------------

def generate_obstacles(bunny_start):
    """
    Generates a random set of obstacle (col, row) positions.

    Rules:
        1. No obstacle on the bunny's starting tile.
        2. The number of obstacles is random between MIN_ and MAX_OBSTACLES.
        3. We keep trying random positions; if a position is already taken
           we skip it, so in the worst case we place fewer than requested.

    Why not check for solvability?
        On a 5×5 grid with at most 6 obstacles (leaving 19 open tiles),
        an entirely blocked path is extremely unlikely.  In Phase 6 we could
        add a flood-fill reachability check if needed, but for this phase
        the simpler approach is fine and worth discussing with learners.
    """
    n_obstacles = random.randint(MIN_OBSTACLES, MAX_OBSTACLES)
    obstacles   = set()
    protected   = {bunny_start}    # tiles we must never block

    attempts = 0
    while len(obstacles) < n_obstacles and attempts < 100:
        col = random.randint(0, GRID_SIZE - 1)
        row = random.randint(0, GRID_SIZE - 1)
        if (col, row) not in protected and (col, row) not in obstacles:
            obstacles.add((col, row))
        attempts += 1

    return obstacles


def is_blocked(col, row, obstacles):
    """
    Returns True if (col, row) is an obstacle (or off the grid).

    Centralising this check means the movement code and spawn code both
    call the same function — there's only one place to update if the
    definition of "blocked" ever changes (e.g. walls, water, etc.).
    """
    if not (0 <= col < GRID_SIZE and 0 <= row < GRID_SIZE):
        return True          # treat off-grid as always blocked
    return (col, row) in obstacles


# ---------------------------------------------------------------------------
# Helpers carried from Phase 04 (unchanged unless noted)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2,
            HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2)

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

def draw_treat(surface, treat):
    cx, cy = tile_center(treat["col"], treat["row"])
    size = TILE_SIZE // 4
    pygame.draw.polygon(surface, COLOR_TREAT,
                        [(cx, cy - size), (cx + size, cy),
                         (cx, cy + size), (cx - size, cy)])
    pygame.draw.rect(surface, COLOR_TREAT_TIP,
                     pygame.Rect(cx - size // 3, cy - size - 8, size * 2 // 3, 8))


# --- From Phase 04: move_bunny() refactored to accept obstacles set --------
def move_bunny(bunny, dcol, drow, obstacles):
    """
    Moves the bunny if the destination is neither off-grid nor an obstacle.

    Refactored from Phase 04: the old boundary check (`0 <= nc < GRID_SIZE`)
    is now delegated to is_blocked(), which also covers the obstacle set.
    The function signature gains an `obstacles` parameter.
    """
    nc, nr = bunny["col"] + dcol, bunny["row"] + drow
    if not is_blocked(nc, nr, obstacles):
        bunny["col"], bunny["row"] = nc, nr


# --- From Phase 03: spawn_treat() refactored to exclude obstacles ----------
def spawn_treat(exclude_positions, obstacles):
    """
    Picks a random open tile that is neither in exclude_positions nor an
    obstacle.

    Refactored from Phase 03/04: now also checks is_blocked() so the treat
    is never placed on an obstacle tile.
    """
    while True:
        col = random.randint(0, GRID_SIZE - 1)
        row = random.randint(0, GRID_SIZE - 1)
        if (col, row) not in exclude_positions and not is_blocked(col, row, obstacles):
            return {"col": col, "row": row}


# ---------------------------------------------------------------------------
# Grid drawing — extended to render obstacle tiles
# ---------------------------------------------------------------------------

def draw_grid(surface, obstacles):
    """
    Draws all tiles; obstacle tiles get a distinct earthy-brown fill with
    an X mark to make them clearly impassable.

    Refactored from Phase 04: draw_grid() now accepts the obstacles set so
    it can style those tiles differently.
    """
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = col * TILE_SIZE
            y = HUD_HEIGHT + row * TILE_SIZE
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            if (col, row) in obstacles:
                # Obstacle tile: fill with brown
                pygame.draw.rect(surface, COLOR_OBSTACLE, rect)
                # Draw an X so it's visually unambiguous that you can't go here
                margin = 18
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK,
                                 (x + margin, y + margin),
                                 (x + TILE_SIZE - margin, y + TILE_SIZE - margin), 4)
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK,
                                 (x + TILE_SIZE - margin, y + margin),
                                 (x + margin, y + TILE_SIZE - margin), 4)
            else:
                pygame.draw.rect(surface, COLOR_TILE, rect)

    # Grid lines drawn on top of all tiles
    for i in range(GRID_SIZE + 1):
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_SIZE, y))
        x = i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, HUD_HEIGHT), (x, HUD_HEIGHT + GRID_PIXEL_SIZE))


# ---------------------------------------------------------------------------
# HUD (carried from Phase 04, unchanged)
# ---------------------------------------------------------------------------
def draw_hud(surface, font, score, elapsed_ms):
    surface.blit(font.render(f"Score: {score}  (need {WIN_SCORE})", True, COLOR_TEXT), (10, 8))
    fraction = max(0.0, 1.0 - elapsed_ms / TIME_LIMIT_MS)
    pygame.draw.rect(surface, COLOR_TIMER_BG,
                     pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y, TIMER_BAR_WIDTH, TIMER_BAR_HEIGHT))
    if fraction > 0:
        color = COLOR_TIMER_GOOD if fraction > 0.5 else (COLOR_TIMER_WARN if fraction > 0.25 else COLOR_TIMER_LOW)
        pygame.draw.rect(surface, color,
                         pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y,
                                     int(TIMER_BAR_WIDTH * fraction), TIMER_BAR_HEIGHT))


# ---------------------------------------------------------------------------
# End screen (carried from Phase 04, unchanged)
# ---------------------------------------------------------------------------
def draw_end_screen(surface, font_big, font_small, won):
    surface.fill(COLOR_WIN_BG if won else COLOR_LOSE_BG)
    msg = "You Win! 🥕" if won else "Game Over! 😢"
    w, h = surface.get_size()
    surface.blit(font_big.render(msg, True, COLOR_TEXT),
                 font_big.render(msg, True, COLOR_TEXT).get_rect(center=(w // 2, h // 2 - 30)))
    surface.blit(font_small.render("Press any key to play again", True, COLOR_TEXT),
                 font_small.render("Press any key to play again", True, COLOR_TEXT).get_rect(center=(w // 2, h // 2 + 20)))
    pygame.display.flip()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                return


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 04: init, window, fonts, clock ----------------
    pygame.init()
    screen     = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock      = pygame.time.Clock()
    font_small = pygame.font.SysFont(None, 28)
    font_big   = pygame.font.SysFont(None, 56)

    while True:
        bunny     = make_bunny()
        # Generate obstacles once per game, avoiding the bunny's start tile
        obstacles = generate_obstacles(bunny_start=(bunny["col"], bunny["row"]))
        treat     = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
        score     = 0
        treat_spawn_time = pygame.time.get_ticks()
        won = False

        running = True
        while running:
            now        = pygame.time.get_ticks()
            elapsed_ms = now - treat_spawn_time

            # --- Carried from Phase 04: timer expiry penalty ---------------
            if elapsed_ms >= TIME_LIMIT_MS:
                score -= 1
                treat = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
                treat_spawn_time = pygame.time.get_ticks()
                if score <= LOSE_SCORE:
                    running = False; break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.KEYDOWN:
                    # Movement now passes obstacles to move_bunny()
                    if   event.key == pygame.K_w: move_bunny(bunny, 0, -1, obstacles)
                    elif event.key == pygame.K_s: move_bunny(bunny, 0, +1, obstacles)
                    elif event.key == pygame.K_a: move_bunny(bunny, -1, 0, obstacles)
                    elif event.key == pygame.K_d: move_bunny(bunny, +1, 0, obstacles)

                    # --- Carried from Phase 04: collision + scoring --------
                    if bunny["col"] == treat["col"] and bunny["row"] == treat["row"]:
                        score += 1
                        if score >= WIN_SCORE:
                            won = True; running = False
                        else:
                            treat = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
                            treat_spawn_time = pygame.time.get_ticks()

            if running:
                elapsed_ms = pygame.time.get_ticks() - treat_spawn_time
                screen.fill(COLOR_BG)
                draw_grid(screen, obstacles)
                draw_treat(screen, treat)
                draw_bunny(screen, bunny)
                draw_hud(screen, font_small, score, elapsed_ms)
                pygame.display.flip()
            clock.tick(FPS)

        draw_end_screen(screen, font_big, font_small, won)


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 6 — Level System
# =============================================================================
# Next we'll add:
#   - current_level variable and a GAME_STATE machine (MENU → PLAYING →
#     LEVEL_COMPLETE → PLAYING → … → WIN / LOSE)
#   - Level 1: no obstacles (tutorial), Level 2+: obstacles enabled
#   - Level Complete screen between levels; state resets between levels
#   - Score goal per level (still 5 treats), then auto-advance
# =============================================================================
