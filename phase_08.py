"""
=============================================================================
PHASE 8 — The Enemy + Power Treats (Levels 4 & 5)
=============================================================================

What this phase adds:
    The enemy placeholder from Phase 6/7 now has real AI: it chases the
    *bunny* (not the treat) using the same greedy pathfinder.  Contact with
    the enemy triggers Game Over — unless the bunny has collected a power
    treat.  Power treats spawn with a 1-in-5 chance; collecting one activates
    a timed "powered up" window during which the bunny can defeat the enemy
    instead.  While powered up, the enemy flashes a scared color.

    This mechanic is directly inspired by Pac-Man's power pellets.

New Pygame concepts introduced this phase:
    - Multiple AI objects with different targets (enemy → bunny, competitor → treat)
    - Timed power-up state using pygame.time.get_ticks()
    - Visual feedback for temporary state: frame-based color flashing
    - Two treat types with different spawn probability (regular vs. power)

Deliverable:
    Levels 4 and 5 have a dangerous enemy.  Power treats appear occasionally.
    Collecting one gives a brief window to turn the tables on the enemy.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 07: all geometry, HUD, level constants — unchanged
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
TIME_LIMITS_MS   = [15_000, 10_000, 8_000, 8_000, 7_000]
MAX_LEVEL        = 5
COMPETITOR_MOVE_RATE = 2
STATE_PLAYING        = "playing"
STATE_LEVEL_COMPLETE = "level_complete"
STATE_GAME_OVER      = "game_over"
STATE_VICTORY        = "victory"
LEVEL_NAMES = {1:"Tutorial", 2:"The Maze", 3:"Competition", 4:"Danger", 5:"Everything"}

# Power-up settings
POWER_TREAT_CHANCE   = 0.2   # 1-in-5 chance a newly spawned treat is a power treat
POWER_UP_DURATION_MS = 5_000 # power-up lasts 5 seconds
ENEMY_MOVE_RATE      = 2     # enemy moves every N player moves (same cadence as competitor)

# --- Carried from Phase 07: color palette, extended with power-treat colors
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
COLOR_LEVEL_BG        = (200, 230, 255)
COLOR_VICTORY_BG      = (255, 215,   0)
COLOR_TIMER_BG        = (180, 180, 180)
COLOR_TIMER_GOOD      = (80,  200, 100)
COLOR_TIMER_WARN      = (255, 200,  40)
COLOR_TIMER_LOW       = (220,  60,  40)
COLOR_OBSTACLE        = (120,  80,  40)
COLOR_OBSTACLE_MARK   = (90,   55,  20)
COLOR_COMPETITOR      = (150, 100, 200)
COLOR_ENEMY           = (200,  60,  60)   # normal enemy: red
COLOR_ENEMY_SCARED    = (100, 150, 255)   # scared (powered-up) enemy: blue

# New: power treat is rendered as a bright star-white diamond
COLOR_POWER_TREAT     = (255, 255,  80)   # bright yellow star
COLOR_BUNNY_POWERED   = (255, 220,  80)   # golden tint when powered up


# ---------------------------------------------------------------------------
# Helpers carried from Phase 07 (unchanged)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2,
            HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2)

def is_blocked(col, row, obstacles):
    return not (0 <= col < GRID_SIZE and 0 <= row < GRID_SIZE) or (col, row) in obstacles

def make_bunny():
    return {"col": GRID_SIZE // 2, "row": GRID_SIZE // 2}

def move_bunny(bunny, dcol, drow, obstacles):
    nc, nr = bunny["col"] + dcol, bunny["row"] + drow
    if not is_blocked(nc, nr, obstacles):
        bunny["col"], bunny["row"] = nc, nr

def generate_obstacles(bunny_start):
    n = random.randint(MIN_OBSTACLES, MAX_OBSTACLES)
    obs = set(); protected = {bunny_start}
    for _ in range(100):
        if len(obs) >= n: break
        c, r = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
        if (c, r) not in protected and (c, r) not in obs:
            obs.add((c, r))
    return obs

def generate_obstacles_clear_corners(bunny_start):
    """
    Like generate_obstacles but also protects the two AI spawn corners so
    the enemy and competitor always start on an open tile.
    """
    protected = {bunny_start, (GRID_SIZE-1, 0), (0, GRID_SIZE-1)}
    n = random.randint(MIN_OBSTACLES, MAX_OBSTACLES)
    obs = set()
    for _ in range(100):
        if len(obs) >= n: break
        c, r = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
        if (c, r) not in protected and (c, r) not in obs:
            obs.add((c, r))
    return obs

def draw_grid(surface, obstacles):
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            x = col * TILE_SIZE; y = HUD_HEIGHT + row * TILE_SIZE
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            if (col, row) in obstacles:
                pygame.draw.rect(surface, COLOR_OBSTACLE, rect)
                m = 18
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK, (x+m, y+m), (x+TILE_SIZE-m, y+TILE_SIZE-m), 4)
                pygame.draw.line(surface, COLOR_OBSTACLE_MARK, (x+TILE_SIZE-m, y+m), (x+m, y+TILE_SIZE-m), 4)
            else:
                pygame.draw.rect(surface, COLOR_TILE, rect)
    for i in range(GRID_SIZE+1):
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, y), (GRID_PIXEL_SIZE, y))
        x = i * TILE_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, HUD_HEIGHT), (x, HUD_HEIGHT+GRID_PIXEL_SIZE))

def draw_hud(surface, font, score, elapsed_ms, time_limit_ms, current_level, powered_up=False):
    """
    --- From Phase 07: draw_hud() --- lightly refactored to show a "POWERED!"
    indicator when the bunny has an active power-up.
    """
    label = f"Lv {current_level}: {LEVEL_NAMES[current_level]}  |  Score: {score}/{WIN_SCORE}"
    if powered_up:
        label += "  ⚡ POWERED!"
    surface.blit(font.render(label, True, COLOR_TEXT), (10, 8))
    fraction = max(0.0, 1.0 - elapsed_ms / time_limit_ms)
    pygame.draw.rect(surface, COLOR_TIMER_BG,
                     pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y, TIMER_BAR_WIDTH, TIMER_BAR_HEIGHT))
    if fraction > 0:
        color = (COLOR_TIMER_GOOD if fraction > 0.5 else
                 COLOR_TIMER_WARN if fraction > 0.25 else COLOR_TIMER_LOW)
        pygame.draw.rect(surface, color,
                         pygame.Rect(TIMER_BAR_X, TIMER_BAR_Y,
                                     int(TIMER_BAR_WIDTH * fraction), TIMER_BAR_HEIGHT))

def draw_transition_screen(surface, font_big, font_med, lines, bg_color):
    surface.fill(bg_color)
    w, h = surface.get_size()
    total_h = len(lines) * 50; start_y = h // 2 - total_h // 2
    for i, (text, font, color) in enumerate(lines):
        surf = font.render(text, True, color)
        surface.blit(surf, surf.get_rect(center=(w // 2, start_y + i * 50)))
    pygame.display.flip()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN: return

def level_description(level):
    descs = {1:"No obstacles — learn the controls!",
             2:"Watch out for the maze walls.",
             3:"A competitor is racing you to the treats!",
             4:"The enemy is hunting you — stay sharp!",
             5:"All features active. Good luck!"}
    return descs.get(level, "")

# --- Competitor (carried from Phase 07, unchanged) -------------------------
def make_competitor():
    return {"col": GRID_SIZE - 1, "row": 0, "move_counter": 0}

def move_toward(mover, target, obstacles):
    """
    Generic greedy single-step move toward target.

    Extracted from Phase 07's move_competitor_toward() so both the competitor
    and the enemy can share the same pathfinding function — different callers,
    different targets (treat vs. bunny), same algorithm.
    """
    cc, cr = mover["col"], mover["row"]
    tc, tr = target["col"], target["row"]
    dcol = tc - cc; drow = tr - cr
    axes = []
    if abs(dcol) >= abs(drow):
        if dcol != 0: axes.append((int(dcol / abs(dcol)), 0))
        if drow != 0: axes.append((0, int(drow / abs(drow))))
    else:
        if drow != 0: axes.append((0, int(drow / abs(drow))))
        if dcol != 0: axes.append((int(dcol / abs(dcol)), 0))
    for sc, sr in axes:
        nc, nr = cc + sc, cr + sr
        if not is_blocked(nc, nr, obstacles):
            mover["col"], mover["row"] = nc, nr
            return

def tick_competitor(competitor, treat, obstacles):
    competitor["move_counter"] += 1
    if competitor["move_counter"] >= COMPETITOR_MOVE_RATE:
        competitor["move_counter"] = 0
        move_toward(competitor, treat, obstacles)

def draw_competitor(surface, competitor):
    cx, cy = tile_center(competitor["col"], competitor["row"])
    size = TILE_SIZE // 2 - 10
    pygame.draw.rect(surface, COLOR_COMPETITOR,
                     pygame.Rect(cx - size, cy - size, size * 2, size * 2), border_radius=8)
    pygame.draw.circle(surface, (255, 255, 255), (cx, cy - size // 3), size // 4)
    pygame.draw.circle(surface, (40, 20, 80),    (cx, cy - size // 3), size // 8)


# ---------------------------------------------------------------------------
# Treat: now supports both regular and power treats
# ---------------------------------------------------------------------------

def spawn_treat(exclude_positions, obstacles):
    """
    --- From Phase 07: spawn_treat() --- extended to randomly assign a
    `is_power` flag with POWER_TREAT_CHANCE probability.
    """
    while True:
        c = random.randint(0, GRID_SIZE-1)
        r = random.randint(0, GRID_SIZE-1)
        if (c, r) not in exclude_positions and not is_blocked(c, r, obstacles):
            return {"col": c, "row": r,
                    "is_power": random.random() < POWER_TREAT_CHANCE}


def draw_treat(surface, treat):
    """
    --- From Phase 07: draw_treat() --- extended to draw power treats as a
    larger, brighter, multi-pointed star-like shape to make them visually
    distinct from regular treats.
    """
    cx, cy = tile_center(treat["col"], treat["row"])

    if treat.get("is_power"):
        # Power treat: large bright-yellow star (two overlapping diamonds,
        # one rotated 45°, giving an 8-point star effect)
        size = TILE_SIZE // 3
        pygame.draw.polygon(surface, COLOR_POWER_TREAT,
                            [(cx, cy - size), (cx + size, cy),
                             (cx, cy + size), (cx - size, cy)])
        small = size * 2 // 3
        pygame.draw.polygon(surface, (255, 230, 100),
                            [(cx - small, cy - small), (cx + small, cy - small),
                             (cx + small, cy + small), (cx - small, cy + small)])
        # Central dot so the two overlapping shapes read as one star
        pygame.draw.circle(surface, (255, 255, 200), (cx, cy), size // 4)
    else:
        # Regular treat: carrot-orange diamond (unchanged from Phase 07)
        size = TILE_SIZE // 4
        pygame.draw.polygon(surface, COLOR_TREAT,
                            [(cx, cy-size), (cx+size, cy), (cx, cy+size), (cx-size, cy)])
        pygame.draw.rect(surface, COLOR_TREAT_TIP,
                         pygame.Rect(cx-size//3, cy-size-8, size*2//3, 8))


# ---------------------------------------------------------------------------
# Bunny drawing — extended to show golden tint when powered up
# ---------------------------------------------------------------------------

def draw_bunny(surface, bunny, powered_up=False):
    """
    --- From Phase 07: draw_bunny() --- extended to accept a powered_up flag.
    When powered up the body color shifts to gold, giving the player instant
    visual confirmation that the power-up is active.
    """
    cx, cy = tile_center(bunny["col"], bunny["row"])
    radius = TILE_SIZE // 2 - 8
    body_color = COLOR_BUNNY_POWERED if powered_up else COLOR_BUNNY
    pygame.draw.circle(surface, body_color, (cx, cy), radius)
    off = radius // 3; er = max(3, radius // 8)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - off, cy - off), er)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + off, cy - off), er)


# ---------------------------------------------------------------------------
# Enemy: state, AI, drawing
# ---------------------------------------------------------------------------

def make_enemy():
    """Starts in the bottom-left corner, away from the bunny and competitor."""
    return {"col": 0, "row": GRID_SIZE - 1, "move_counter": 0}


def tick_enemy(enemy, bunny, obstacles):
    """
    Moves the enemy one step closer to the bunny every ENEMY_MOVE_RATE
    player moves, using the same greedy pathfinder as the competitor.

    The key difference from the competitor is the *target*: the competitor
    chases the treat, the enemy chases the bunny.  Using move_toward() with
    a different target argument demonstrates how the same algorithm serves
    two very different purposes.
    """
    enemy["move_counter"] += 1
    if enemy["move_counter"] >= ENEMY_MOVE_RATE:
        enemy["move_counter"] = 0
        move_toward(enemy, bunny, obstacles)


def draw_enemy(surface, enemy, powered_up=False):
    """
    Draws the enemy as a red circle (normal) or a flashing blue circle
    (scared, when the bunny is powered up).

    Flashing effect:
        We use pygame.time.get_ticks() to get a millisecond timestamp, then
        check whether the current 250ms interval is even or odd.  Every
        other quarter-second the scared enemy is drawn white instead of blue,
        creating a simple two-frame flash without any extra state variables.

    This is the same idea used in Pac-Man's flashing ghost mechanic!
    """
    cx, cy = tile_center(enemy["col"], enemy["row"])
    radius = TILE_SIZE // 2 - 10

    if powered_up:
        # Flash between blue and white every 250 ms
        flash = (pygame.time.get_ticks() // 250) % 2 == 0
        color = COLOR_ENEMY_SCARED if flash else (220, 240, 255)
    else:
        color = COLOR_ENEMY

    pygame.draw.circle(surface, color, (cx, cy), radius)
    # Enemy's eyes — two small white dots staring at the bunny
    off = radius // 3
    pygame.draw.circle(surface, (255, 255, 255), (cx - off, cy - off), radius // 5)
    pygame.draw.circle(surface, (255, 255, 255), (cx + off, cy - off), radius // 5)
    # Pupils
    pygame.draw.circle(surface, (30, 10, 10), (cx - off + 2, cy - off + 1), radius // 10)
    pygame.draw.circle(surface, (30, 10, 10), (cx + off + 2, cy - off + 1), radius // 10)


# ---------------------------------------------------------------------------
# Level setup
# ---------------------------------------------------------------------------

def setup_level(level, bunny):
    """
    --- From Phase 07: setup_level() --- refactored to use
    generate_obstacles_clear_corners() when level >= 4 so enemy and
    competitor always start on open tiles.
    """
    if level >= 4:
        obstacles = generate_obstacles_clear_corners((bunny["col"], bunny["row"]))
    elif level >= 2:
        obstacles = generate_obstacles((bunny["col"], bunny["row"]))
    else:
        obstacles = set()
    competitor = make_competitor() if level >= 3 else None
    enemy      = make_enemy()      if level >= 4 else None
    return obstacles, competitor, enemy


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 07: init, window, fonts, clock ----------------
    pygame.init()
    screen     = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock      = pygame.time.Clock()
    font_small = pygame.font.SysFont(None, 26)
    font_med   = pygame.font.SysFont(None, 36)
    font_big   = pygame.font.SysFont(None, 56)

    current_level = 1

    draw_transition_screen(screen, font_big, font_med, [
        (f"Level {current_level}: {LEVEL_NAMES[current_level]}", font_big, COLOR_TEXT),
        (level_description(current_level), font_med, (80, 60, 40)),
        ("Press any key to start", font_small, COLOR_TEXT),
    ], COLOR_LEVEL_BG)

    while True:
        bunny      = make_bunny()
        time_limit = TIME_LIMITS_MS[current_level - 1]
        obstacles, competitor, enemy = setup_level(current_level, bunny)

        exclude = {(bunny["col"], bunny["row"])}
        if competitor: exclude.add((competitor["col"], competitor["row"]))
        if enemy:      exclude.add((enemy["col"], enemy["row"]))
        treat = spawn_treat(exclude, obstacles)
        score = 0
        treat_spawn_time = pygame.time.get_ticks()

        # Power-up state
        powered_up       = False
        power_up_end_ms  = 0    # absolute timestamp when the power-up expires

        state = STATE_PLAYING

        while state == STATE_PLAYING:
            now        = pygame.time.get_ticks()
            elapsed_ms = now - treat_spawn_time

            # Power-up expiry check (frame-independent)
            if powered_up and now >= power_up_end_ms:
                powered_up = False

            # --- Carried from Phase 07: timer penalty ----------------------
            if elapsed_ms >= time_limit:
                score -= 1
                exclude = {(bunny["col"], bunny["row"])}
                if competitor: exclude.add((competitor["col"], competitor["row"]))
                if enemy:      exclude.add((enemy["col"], enemy["row"]))
                treat = spawn_treat(exclude, obstacles)
                treat_spawn_time = pygame.time.get_ticks()
                if score <= LOSE_SCORE:
                    state = STATE_GAME_OVER

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                elif event.type == pygame.KEYDOWN and state == STATE_PLAYING:
                    moved = False
                    if   event.key == pygame.K_w: move_bunny(bunny, 0, -1, obstacles); moved = True
                    elif event.key == pygame.K_s: move_bunny(bunny, 0, +1, obstacles); moved = True
                    elif event.key == pygame.K_a: move_bunny(bunny, -1, 0, obstacles); moved = True
                    elif event.key == pygame.K_d: move_bunny(bunny, +1, 0, obstacles); moved = True

                    if moved:
                        # -------------------------------------------------------
                        # Tick competitor and enemy AI
                        # -------------------------------------------------------
                        if competitor:
                            tick_competitor(competitor, treat, obstacles)
                            if (competitor["col"] == treat["col"] and
                                    competitor["row"] == treat["row"]):
                                exclude = {(bunny["col"], bunny["row"])}
                                if competitor: exclude.add((competitor["col"], competitor["row"]))
                                if enemy:      exclude.add((enemy["col"], enemy["row"]))
                                treat = spawn_treat(exclude, obstacles)
                                treat_spawn_time = pygame.time.get_ticks()

                        if enemy:
                            tick_enemy(enemy, bunny, obstacles)

                            # -------------------------------------------------------
                            # Enemy–bunny collision
                            # -------------------------------------------------------
                            if (enemy["col"] == bunny["col"] and
                                    enemy["row"] == bunny["row"]):
                                if powered_up:
                                    # Bunny defeats the enemy!  (Pac-Man power pellet mechanic)
                                    # Enemy respawns in its start corner.
                                    enemy["col"] = 0
                                    enemy["row"] = GRID_SIZE - 1
                                    enemy["move_counter"] = 0
                                else:
                                    state = STATE_GAME_OVER

                    # -------------------------------------------------------
                    # Bunny–treat collision
                    # -------------------------------------------------------
                    if (state == STATE_PLAYING and
                            bunny["col"] == treat["col"] and bunny["row"] == treat["row"]):

                        if treat.get("is_power"):
                            # Power treat collected — start the power-up window
                            powered_up      = True
                            power_up_end_ms = pygame.time.get_ticks() + POWER_UP_DURATION_MS
                            # Power treats don't add to the score; respawn a new treat
                            exclude = {(bunny["col"], bunny["row"])}
                            if competitor: exclude.add((competitor["col"], competitor["row"]))
                            if enemy:      exclude.add((enemy["col"], enemy["row"]))
                            treat = spawn_treat(exclude, obstacles)
                            treat_spawn_time = pygame.time.get_ticks()
                        else:
                            score += 1
                            if score >= WIN_SCORE:
                                state = (STATE_VICTORY if current_level >= MAX_LEVEL
                                         else STATE_LEVEL_COMPLETE)
                            else:
                                exclude = {(bunny["col"], bunny["row"])}
                                if competitor: exclude.add((competitor["col"], competitor["row"]))
                                if enemy:      exclude.add((enemy["col"], enemy["row"]))
                                treat = spawn_treat(exclude, obstacles)
                                treat_spawn_time = pygame.time.get_ticks()

            if state == STATE_PLAYING:
                elapsed_ms = pygame.time.get_ticks() - treat_spawn_time
                screen.fill(COLOR_BG)
                draw_grid(screen, obstacles)
                draw_treat(screen, treat)
                if competitor: draw_competitor(screen, competitor)
                if enemy:      draw_enemy(screen, enemy, powered_up)
                draw_bunny(screen, bunny, powered_up)
                draw_hud(screen, font_small, score, elapsed_ms, time_limit, current_level, powered_up)
                pygame.display.flip()
            clock.tick(FPS)

        # --- Carried from Phase 07: state transitions ----------------------
        if state == STATE_LEVEL_COMPLETE:
            draw_transition_screen(screen, font_big, font_med, [
                (f"Level {current_level} Complete!", font_big, (40, 120, 40)),
                (f"On to Level {current_level+1}: {LEVEL_NAMES[current_level+1]}", font_med, COLOR_TEXT),
                ("Press any key to continue", font_small, COLOR_TEXT),
            ], COLOR_LEVEL_BG)
            current_level += 1
            draw_transition_screen(screen, font_big, font_med, [
                (f"Level {current_level}: {LEVEL_NAMES[current_level]}", font_big, COLOR_TEXT),
                (level_description(current_level), font_med, (80, 60, 40)),
                ("Press any key to start", font_small, COLOR_TEXT),
            ], COLOR_LEVEL_BG)
        elif state == STATE_VICTORY:
            draw_transition_screen(screen, font_big, font_med, [
                ("You cleared ALL levels!", font_big, (180, 120, 0)),
                ("Bunny Burrow champion!", font_med, COLOR_TEXT),
                ("Press any key to play again", font_small, COLOR_TEXT),
            ], COLOR_VICTORY_BG)
            current_level = 1
        elif state == STATE_GAME_OVER:
            draw_transition_screen(screen, font_big, font_med, [
                ("Game Over!", font_big, (180, 40, 40)),
                (f"Reached Level {current_level}", font_med, COLOR_TEXT),
                ("Press any key to try again", font_small, COLOR_TEXT),
            ], COLOR_LOSE_BG)
            current_level = 1


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 9 — Animal Selection Screen
# =============================================================================
# Next we'll add:
#   - A SELECTING game state shown before PLAYING begins
#   - 4 animal options displayed as labeled colored buttons
#   - Mouse click detection with rect.collidepoint() to pick a character
#   - The chosen animal's color/label carries through into gameplay
# =============================================================================
