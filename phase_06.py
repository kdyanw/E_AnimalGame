"""
=============================================================================
PHASE 6 — Level System
=============================================================================

What this phase adds:
    The game now has five distinct levels that activate features one by one.
    Winning a level (scoring WIN_SCORE treats) shows a "Level Complete"
    screen and advances to the next.  Losing triggers a "Game Over" screen.
    Winning all five levels shows a final victory screen.

    Level overview:
        1 — Tutorial    : no obstacles, generous timer.  Learn the controls.
        2 — The Maze    : obstacles appear.  Navigate around them.
        3 — Competition : a competitor AI races the bunny to the treat.
                          (The competitor is a placeholder this phase;
                           its real AI arrives in Phase 7.)
        4 — Danger      : an enemy chases the bunny (placeholder this phase;
                           real AI arrives in Phase 8).
        5 — Everything  : all of the above, plus power treats
                          (placeholder; implemented in Phase 8).

New Pygame concepts introduced this phase:
    - Game state machines   : a string variable (STATE) drives which screen
                              is rendered and which events are processed
    - Conditional features  : `if current_level >= 2: use obstacles`
    - Screen transitions    : fill + render text + wait for key / auto-advance

Deliverable:
    The game launches into Level 1 (clean and easy).  Reaching WIN_SCORE
    points advances to Level 2, which adds obstacles.  The scaffolding is
    in place to keep adding levels.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 05: grid geometry, HUD, timer, win/lose — unchanged
GRID_SIZE       = 5
TILE_SIZE       = 100
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE
HUD_HEIGHT      = 60
WINDOW_WIDTH    = GRID_PIXEL_SIZE
WINDOW_HEIGHT   = GRID_PIXEL_SIZE + HUD_HEIGHT
FPS             = 30
WIN_SCORE       = 5
LOSE_SCORE      = -3
TIMER_BAR_X      = 10
TIMER_BAR_Y      = 34
TIMER_BAR_WIDTH  = WINDOW_WIDTH - 20
TIMER_BAR_HEIGHT = 14
MIN_OBSTACLES    = 3
MAX_OBSTACLES    = 6

# Timer limit can now differ per level — Level 1 is more generous.
# We store them per level (index = level number - 1).
TIME_LIMITS_MS = [15_000, 10_000, 8_000, 8_000, 7_000]

MAX_LEVEL = 5   # total number of levels

# Game state machine labels
STATE_PLAYING        = "playing"
STATE_LEVEL_COMPLETE = "level_complete"
STATE_GAME_OVER      = "game_over"
STATE_VICTORY        = "victory"        # cleared all levels!

# --- Carried from Phase 05: color palette, unchanged ----------------------
COLOR_BG              = (210, 235, 200)
COLOR_TILE            = (230, 245, 220)
COLOR_GRID_LINE       = (160, 200, 150)
COLOR_BUNNY           = (255, 255, 255)
COLOR_BUNNY_EYE       = (80,  50,  30)
COLOR_TREAT           = (255, 140,   0)
COLOR_TREAT_TIP       = (100, 180,  60)
COLOR_TEXT            = (60,   40,  20)
COLOR_WIN_BG          = (255, 240, 180)
COLOR_LOSE_BG         = (255, 200, 200)
COLOR_TIMER_BG        = (180, 180, 180)
COLOR_TIMER_GOOD      = (80,  200, 100)
COLOR_TIMER_WARN      = (255, 200,  40)
COLOR_TIMER_LOW       = (220,  60,  40)
COLOR_OBSTACLE        = (120,  80,  40)
COLOR_OBSTACLE_MARK   = (90,   55,  20)

# New: level-complete transition screen
COLOR_LEVEL_BG  = (200, 230, 255)   # calm blue for "level done"
COLOR_VICTORY_BG = (255, 215, 0)    # gold for "all levels cleared"

# Placeholder colors for competitor and enemy (their art comes in Ph 7 & 8)
COLOR_COMPETITOR = (150, 100, 200)   # purple placeholder
COLOR_ENEMY      = (200,  60,  60)   # red placeholder


# ---------------------------------------------------------------------------
# Level metadata
# ---------------------------------------------------------------------------

LEVEL_NAMES = {
    1: "Tutorial",
    2: "The Maze",
    3: "Competition",
    4: "Danger",
    5: "Everything",
}

def level_description(level):
    """Returns a short description shown on the level-start transition."""
    descs = {
        1: "No obstacles — learn the controls!",
        2: "Watch out for the maze walls.",
        3: "A competitor is racing you to the treats!",
        4: "The enemy is hunting you — stay sharp!",
        5: "All features active. Good luck!",
    }
    return descs.get(level, "")


# ---------------------------------------------------------------------------
# Helpers carried from Phase 05 (unchanged)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2,
            HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2)

def is_blocked(col, row, obstacles):
    if not (0 <= col < GRID_SIZE and 0 <= row < GRID_SIZE):
        return True
    return (col, row) in obstacles

def make_bunny():
    return {"col": GRID_SIZE // 2, "row": GRID_SIZE // 2}

def draw_bunny(surface, bunny):
    cx, cy = tile_center(bunny["col"], bunny["row"])
    radius = TILE_SIZE // 2 - 8
    pygame.draw.circle(surface, COLOR_BUNNY, (cx, cy), radius)
    off = radius // 3; er = max(3, radius // 8)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - off, cy - off), er)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + off, cy - off), er)

def move_bunny(bunny, dcol, drow, obstacles):
    nc, nr = bunny["col"] + dcol, bunny["row"] + drow
    if not is_blocked(nc, nr, obstacles):
        bunny["col"], bunny["row"] = nc, nr

def generate_obstacles(bunny_start):
    n = random.randint(MIN_OBSTACLES, MAX_OBSTACLES)
    obs = set()
    protected = {bunny_start}
    for _ in range(100):
        if len(obs) >= n: break
        c, r = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
        if (c, r) not in protected and (c, r) not in obs:
            obs.add((c, r))
    return obs

def spawn_treat(exclude_positions, obstacles):
    while True:
        c = random.randint(0, GRID_SIZE-1)
        r = random.randint(0, GRID_SIZE-1)
        if (c, r) not in exclude_positions and not is_blocked(c, r, obstacles):
            return {"col": c, "row": r}

def draw_treat(surface, treat):
    cx, cy = tile_center(treat["col"], treat["row"])
    size = TILE_SIZE // 4
    pygame.draw.polygon(surface, COLOR_TREAT,
                        [(cx, cy-size), (cx+size, cy), (cx, cy+size), (cx-size, cy)])
    pygame.draw.rect(surface, COLOR_TREAT_TIP,
                     pygame.Rect(cx-size//3, cy-size-8, size*2//3, 8))

def draw_grid(surface, obstacles):
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = col * TILE_SIZE
            y = HUD_HEIGHT + row * TILE_SIZE
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            if (col, row) in obstacles:
                pygame.draw.rect(surface, COLOR_OBSTACLE, rect)
                m = 18
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK,
                                 (x+m, y+m), (x+TILE_SIZE-m, y+TILE_SIZE-m), 4)
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK,
                                 (x+TILE_SIZE-m, y+m), (x+m, y+TILE_SIZE-m), 4)
            else:
                pygame.draw.rect(surface, COLOR_TILE, rect)
    for i in range(GRID_SIZE+1):
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_SIZE, y))
        x = i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, HUD_HEIGHT), (x, HUD_HEIGHT+GRID_PIXEL_SIZE))

def draw_hud(surface, font, score, elapsed_ms, time_limit_ms, current_level):
    """
    --- From Phase 05: draw_hud() --- lightly refactored to show the current
    level number and to accept a per-level time_limit_ms. ---
    """
    surface.blit(font.render(
        f"Lv {current_level}: {LEVEL_NAMES[current_level]}  |  Score: {score}/{WIN_SCORE}",
        True, COLOR_TEXT), (10, 8))
    fraction = max(0.0, 1.0 - elapsed_ms / time_limit_ms)
    pygame.draw.rect(surface, COLOR_TIMER_BG,
                     pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y, TIMER_BAR_WIDTH, TIMER_BAR_HEIGHT))
    if fraction > 0:
        color = (COLOR_TIMER_GOOD if fraction > 0.5 else
                 COLOR_TIMER_WARN if fraction > 0.25 else COLOR_TIMER_LOW)
        pygame.draw.rect(surface, color,
                         pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y,
                                     int(TIMER_BAR_WIDTH * fraction), TIMER_BAR_HEIGHT))


# ---------------------------------------------------------------------------
# Placeholder character renderers (Level 3 / 4 / 5 stubs)
# ---------------------------------------------------------------------------

def make_competitor():
    """Starts in the top-right corner.  AI movement arrives in Phase 7."""
    return {"col": GRID_SIZE - 1, "row": 0}

def draw_competitor(surface, competitor):
    """Purple square placeholder — Phase 7 adds movement logic."""
    cx, cy = tile_center(competitor["col"], competitor["row"])
    size = TILE_SIZE // 2 - 10
    pygame.draw.rect(surface, COLOR_COMPETITOR,
                     pygame.Rect(cx - size, cy - size, size * 2, size * 2))

def make_enemy():
    """Starts in the bottom-left corner.  AI movement arrives in Phase 8."""
    return {"col": 0, "row": GRID_SIZE - 1}

def draw_enemy(surface, enemy, _powered_up=False):
    """Red circle placeholder — Phase 8 adds movement and power-treat logic."""
    cx, cy = tile_center(enemy["col"], enemy["row"])
    pygame.draw.circle(surface, COLOR_ENEMY, (cx, cy), TILE_SIZE // 2 - 10)


# ---------------------------------------------------------------------------
# Transition screens
# ---------------------------------------------------------------------------

def draw_transition_screen(surface, font_big, font_small, lines, bg_color):
    """
    Generic blocking screen: fills the background, renders a list of text
    lines centered on screen, then waits for any keypress.

    Game state machines need transitions.  Rather than duplicating the
    fill-render-blit-wait pattern for every screen, we pass a list of
    (text, font, color) tuples so one function handles all transitions.
    """
    surface.fill(bg_color)
    w, h = surface.get_size()
    total_h = len(lines) * 50
    start_y = h // 2 - total_h // 2

    for i, (text, font, color) in enumerate(lines):
        surf = font.render(text, True, color)
        surface.blit(surf, surf.get_rect(center=(w // 2, start_y + i * 50)))

    pygame.display.flip()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                return


# ---------------------------------------------------------------------------
# Level setup
# ---------------------------------------------------------------------------

def setup_level(level, bunny):
    """
    Returns (obstacles, competitor, enemy) for the given level.

    This is the single place where level-conditional feature activation
    lives.  Each caller just reads the return values rather than embedding
    `if level >= 2` logic throughout the code.
    """
    obstacles  = generate_obstacles((bunny["col"], bunny["row"])) if level >= 2 else set()
    competitor = make_competitor() if level >= 3 else None
    enemy      = make_enemy()      if level >= 4 else None
    return obstacles, competitor, enemy


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 05: init, window, fonts, clock ----------------
    pygame.init()
    screen     = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock      = pygame.time.Clock()
    font_small = pygame.font.SysFont(None, 26)
    font_med   = pygame.font.SysFont(None, 36)
    font_big   = pygame.font.SysFont(None, 56)

    current_level = 1

    # Show level intro before the first level starts
    draw_transition_screen(screen, font_big, font_med, [
        (f"Level {current_level}: {LEVEL_NAMES[current_level]}", font_big, COLOR_TEXT),
        (level_description(current_level), font_med, (80, 60, 40)),
        ("Press any key to start", font_small, COLOR_TEXT),
    ], COLOR_LEVEL_BG)

    while True:   # outer: game restart if all levels cleared or game over
        bunny        = make_bunny()
        time_limit   = TIME_LIMITS_MS[current_level - 1]
        obstacles, competitor, enemy = setup_level(current_level, bunny)
        treat        = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
        score        = 0
        treat_spawn_time = pygame.time.get_ticks()
        state        = STATE_PLAYING

        while state == STATE_PLAYING:
            now        = pygame.time.get_ticks()
            elapsed_ms = now - treat_spawn_time

            # --- Carried from Phase 05: timer penalty ----------------------
            if elapsed_ms >= time_limit:
                score -= 1
                treat = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
                treat_spawn_time = pygame.time.get_ticks()
                if score <= LOSE_SCORE:
                    state = STATE_GAME_OVER

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.KEYDOWN and state == STATE_PLAYING:
                    if   event.key == pygame.K_w: move_bunny(bunny, 0, -1, obstacles)
                    elif event.key == pygame.K_s: move_bunny(bunny, 0, +1, obstacles)
                    elif event.key == pygame.K_a: move_bunny(bunny, -1, 0, obstacles)
                    elif event.key == pygame.K_d: move_bunny(bunny, +1, 0, obstacles)

                    if bunny["col"] == treat["col"] and bunny["row"] == treat["row"]:
                        score += 1
                        if score >= WIN_SCORE:
                            state = (STATE_VICTORY if current_level >= MAX_LEVEL
                                     else STATE_LEVEL_COMPLETE)
                        else:
                            treat = spawn_treat({(bunny["col"], bunny["row"])}, obstacles)
                            treat_spawn_time = pygame.time.get_ticks()

            if state == STATE_PLAYING:
                elapsed_ms = pygame.time.get_ticks() - treat_spawn_time
                screen.fill(COLOR_BG)
                draw_grid(screen, obstacles)
                draw_treat(screen, treat)
                # Draw placeholders for higher-level characters if active
                if competitor: draw_competitor(screen, competitor)
                if enemy:      draw_enemy(screen, enemy)
                draw_bunny(screen, bunny)
                draw_hud(screen, font_small, score, elapsed_ms, time_limit, current_level)
                pygame.display.flip()
            clock.tick(FPS)

        # ---------------------------------------------------------------
        # State transitions
        # ---------------------------------------------------------------
        if state == STATE_LEVEL_COMPLETE:
            draw_transition_screen(screen, font_big, font_med, [
                (f"Level {current_level} Complete!", font_big, (40, 120, 40)),
                (f"On to Level {current_level + 1}: {LEVEL_NAMES[current_level + 1]}", font_med, COLOR_TEXT),
                ("Press any key to continue", font_small, COLOR_TEXT),
            ], COLOR_LEVEL_BG)
            current_level += 1
            # Reset bunny; regenerate obstacles for new level
            bunny = make_bunny()
            draw_transition_screen(screen, font_big, font_med, [
                (f"Level {current_level}: {LEVEL_NAMES[current_level]}", font_big, COLOR_TEXT),
                (level_description(current_level), font_med, (80, 60, 40)),
                ("Press any key to start", font_small, COLOR_TEXT),
            ], COLOR_LEVEL_BG)

        elif state == STATE_VICTORY:
            draw_transition_screen(screen, font_big, font_med, [
                ("You cleared ALL levels!", font_big, (180, 120, 0)),
                ("You are the Bunny Burrow champion!", font_med, COLOR_TEXT),
                ("Press any key to play again", font_small, COLOR_TEXT),
            ], COLOR_VICTORY_BG)
            current_level = 1

        elif state == STATE_GAME_OVER:
            draw_transition_screen(screen, font_big, font_med, [
                ("Game Over!", font_big, (180, 40, 40)),
                (f"You reached Level {current_level}", font_med, COLOR_TEXT),
                ("Press any key to try again", font_small, COLOR_TEXT),
            ], COLOR_LOSE_BG)
            current_level = 1


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 7 — Competition AI (Level 3)
# =============================================================================
# Next we'll add:
#   - Greedy pathfinding for the competitor: move toward the treat each turn
#   - Competitor move rate tied to player moves (moves every N player moves)
#   - If competitor reaches the treat first: treat respawns, player misses a point
#   - The competitor becomes a real threat in Level 3 gameplay
# =============================================================================
