"""
=============================================================================
PHASE 7 — Competition AI (Level 3 Feature)
=============================================================================

What this phase adds:
    The competitor placeholder from Phase 6 now has a real brain.  Each time
    the player makes a move, the competitor also takes a step toward the
    treat using a simple "greedy" pathfinder: it compares its position to
    the treat's position and moves along whichever axis has the greater
    distance.  If the competitor lands on the treat before the bunny, the
    treat respawns and the player misses out on the point.

New Pygame concepts introduced this phase:
    - Simple AI / greedy pathfinding : compare positions, pick the bigger axis
    - Turn-based AI pacing           : competitor moves every N player moves,
                                       not in real time — tunable difficulty
    - Competitive collision          : competitor reaching the treat is a
                                       separate collision check from player's

Deliverable:
    Level 3 has a second character racing the bunny to the treat.  The game
    requires the player to think about speed and positioning.

=============================================================================
"""

import pygame
import sys
import random


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 06: all geometry, HUD, level, state labels — unchanged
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
STATE_PLAYING        = "playing"
STATE_LEVEL_COMPLETE = "level_complete"
STATE_GAME_OVER      = "game_over"
STATE_VICTORY        = "victory"
LEVEL_NAMES = {1:"Tutorial", 2:"The Maze", 3:"Competition", 4:"Danger", 5:"Everything"}

# How many player moves between each competitor move.
# 2 = competitor moves every other player move (quite challenging on a 5×5 grid).
COMPETITOR_MOVE_RATE = 2

# --- Carried from Phase 06: color palette, unchanged ----------------------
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
COLOR_COMPETITOR      = (150, 100, 200)   # purple
COLOR_ENEMY           = (200,  60,  60)   # red placeholder


# ---------------------------------------------------------------------------
# Helpers carried from Phase 06 (unchanged)
# ---------------------------------------------------------------------------
def tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2,
            HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2)

def is_blocked(col, row, obstacles):
    return not (0 <= col < GRID_SIZE and 0 <= row < GRID_SIZE) or (col, row) in obstacles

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
    obs = set(); protected = {bunny_start}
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

def draw_hud(surface, font, score, elapsed_ms, time_limit_ms, current_level):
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

def draw_transition_screen(surface, font_big, font_med, lines, bg_color):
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
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN: return

def level_description(level):
    descs = {1:"No obstacles — learn the controls!",
             2:"Watch out for the maze walls.",
             3:"A competitor is racing you to the treats!",
             4:"The enemy is hunting you — stay sharp!",
             5:"All features active. Good luck!"}
    return descs.get(level, "")


# ---------------------------------------------------------------------------
# Competitor: state, movement AI, and drawing
# ---------------------------------------------------------------------------

def make_competitor():
    """Starts in the top-right corner, away from the bunny's center start."""
    return {"col": GRID_SIZE - 1, "row": 0, "move_counter": 0}


def move_competitor_toward(competitor, target, obstacles):
    """
    Greedy single-step pathfinder: move one tile closer to `target`.

    Algorithm:
        1. Calculate horizontal distance (dcol) and vertical distance (drow)
           to the target.
        2. Try to move along the axis with the larger gap first.
        3. If that direction is blocked, try the other axis.
        4. If both are blocked, stay put.

    Why "greedy"?
        This always takes the locally best step without planning ahead.  It
        is not optimal (it can get stuck in certain obstacle layouts), but it
        is very simple to implement and understand — perfect for a tutorial.
        Proper pathfinding (like A* or BFS) will be a future extension.

    Why try the larger axis first?
        Moving along the axis with more remaining distance reduces total
        Manhattan distance most efficiently.  It also makes the competitor
        feel "smart" without any look-ahead.
    """
    cc, cr = competitor["col"], competitor["row"]
    tc, tr = target["col"],    target["row"]

    dcol = tc - cc   # positive = need to move right, negative = left
    drow = tr - cr   # positive = need to move down,  negative = up

    # Prefer whichever axis has the greater gap
    axes = []
    if abs(dcol) >= abs(drow):
        if dcol != 0: axes.append((int(dcol / abs(dcol)), 0))   # horizontal first
        if drow != 0: axes.append((0, int(drow / abs(drow))))   # then vertical
    else:
        if drow != 0: axes.append((0, int(drow / abs(drow))))   # vertical first
        if dcol != 0: axes.append((int(dcol / abs(dcol)), 0))   # then horizontal

    for step_c, step_r in axes:
        nc, nr = cc + step_c, cr + step_r
        if not is_blocked(nc, nr, obstacles):
            competitor["col"], competitor["row"] = nc, nr
            return   # moved successfully — done for this turn


def tick_competitor(competitor, treat, obstacles):
    """
    Called once per player move.  The competitor only actually moves every
    COMPETITOR_MOVE_RATE player moves, controlled by a move_counter.

    Why throttle the competitor?
        On a 5×5 grid, greedy movement is very efficient — an unthrottled
        competitor would almost always win.  Moving every 2 player moves
        creates a fairer, more interesting race.
    """
    competitor["move_counter"] += 1
    if competitor["move_counter"] >= COMPETITOR_MOVE_RATE:
        competitor["move_counter"] = 0
        move_competitor_toward(competitor, treat, obstacles)


def draw_competitor(surface, competitor):
    """
    --- From Phase 06: draw_competitor() placeholder --- upgraded with a
    more characterful rounded-square shape and an eye to distinguish it
    from the bunny.
    """
    cx, cy = tile_center(competitor["col"], competitor["row"])
    size = TILE_SIZE // 2 - 10
    # Body: purple rounded rectangle (just a rect for now)
    pygame.draw.rect(surface, COLOR_COMPETITOR,
                     pygame.Rect(cx - size, cy - size, size * 2, size * 2),
                     border_radius=8)
    # Single eye (the competitor is slightly sinister)
    pygame.draw.circle(surface, (255, 255, 255), (cx, cy - size // 3), size // 4)
    pygame.draw.circle(surface, (40, 20, 80),    (cx, cy - size // 3), size // 8)


# ---------------------------------------------------------------------------
# Enemy placeholder (carried from Phase 06, real AI in Phase 8)
# ---------------------------------------------------------------------------
def make_enemy():
    return {"col": 0, "row": GRID_SIZE - 1}

def draw_enemy(surface, enemy, _powered_up=False):
    cx, cy = tile_center(enemy["col"], enemy["row"])
    pygame.draw.circle(surface, COLOR_ENEMY, (cx, cy), TILE_SIZE // 2 - 10)


# ---------------------------------------------------------------------------
# Level setup helper (refactored from Phase 06 to include move_counter)
# ---------------------------------------------------------------------------
def setup_level(level, bunny):
    obstacles  = generate_obstacles((bunny["col"], bunny["row"])) if level >= 2 else set()
    competitor = make_competitor() if level >= 3 else None
    enemy      = make_enemy()     if level >= 4 else None
    return obstacles, competitor, enemy


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 06: init, window, fonts, clock ----------------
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

        # Build exclude set for treat spawn
        exclude = {(bunny["col"], bunny["row"])}
        if competitor: exclude.add((competitor["col"], competitor["row"]))
        treat = spawn_treat(exclude, obstacles)
        score = 0
        treat_spawn_time = pygame.time.get_ticks()
        state = STATE_PLAYING

        while state == STATE_PLAYING:
            now        = pygame.time.get_ticks()
            elapsed_ms = now - treat_spawn_time

            # --- Carried from Phase 06: timer penalty ----------------------
            if elapsed_ms >= time_limit:
                score -= 1
                exclude = {(bunny["col"], bunny["row"])}
                if competitor: exclude.add((competitor["col"], competitor["row"]))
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
                        # Tick the competitor AI after each player move
                        # -------------------------------------------------------
                        if competitor:
                            tick_competitor(competitor, treat, obstacles)

                            # Did the competitor reach the treat?
                            # If so, treat respawns; player misses the point.
                            if (competitor["col"] == treat["col"] and
                                    competitor["row"] == treat["row"]):
                                exclude = {(bunny["col"], bunny["row"]),
                                           (competitor["col"], competitor["row"])}
                                treat = spawn_treat(exclude, obstacles)
                                treat_spawn_time = pygame.time.get_ticks()

                    # Did the bunny reach the treat?
                    if bunny["col"] == treat["col"] and bunny["row"] == treat["row"]:
                        score += 1
                        if score >= WIN_SCORE:
                            state = (STATE_VICTORY if current_level >= MAX_LEVEL
                                     else STATE_LEVEL_COMPLETE)
                        else:
                            exclude = {(bunny["col"], bunny["row"])}
                            if competitor: exclude.add((competitor["col"], competitor["row"]))
                            treat = spawn_treat(exclude, obstacles)
                            treat_spawn_time = pygame.time.get_ticks()

            if state == STATE_PLAYING:
                elapsed_ms = pygame.time.get_ticks() - treat_spawn_time
                screen.fill(COLOR_BG)
                draw_grid(screen, obstacles)
                draw_treat(screen, treat)
                if competitor: draw_competitor(screen, competitor)
                if enemy:      draw_enemy(screen, enemy)
                draw_bunny(screen, bunny)
                draw_hud(screen, font_small, score, elapsed_ms, time_limit, current_level)
                pygame.display.flip()
            clock.tick(FPS)

        # --- Carried from Phase 06: state transitions ----------------------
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
# COMING UP IN PHASE 8 — The Enemy + Power Treats (Levels 4 & 5)
# =============================================================================
# Next we'll add:
#   - Enemy AI: greedy movement toward the *bunny* instead of the treat
#   - Contact with the enemy → Game Over (unless powered up)
#   - Power treats: 1-in-5 chance spawn; when collected → powered-up mode
#   - Powered up: touching the enemy defeats it (respawns in corner)
#   - Visual feedback: enemy flashes a scared color during powered-up window
#   - pygame.time.get_ticks() tracks how long the power-up lasts
# =============================================================================
