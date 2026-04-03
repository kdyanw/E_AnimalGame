"""
=============================================================================
PHASE 2 — The Bunny: Drawing and WASD Movement
=============================================================================

What this phase adds:
    A bunny character appears on the grid and moves one tile at a time in
    response to WASD key presses.  The bunny starts in the center of the
    board.  Two key ideas are introduced here: (1) keeping game *state*
    (where the bunny is) separate from *drawing* (how to render it), and
    (2) validating a move before applying it so the bunny cannot walk off
    the edge of the board.

New Pygame concepts introduced this phase:
    - pygame.KEYDOWN          : event fired once when a key is first pressed
    - event.key               : which key triggered the event
    - pygame.K_w / K_a / K_s / K_d : key constants for the WASD keys
    - pygame.draw.circle()    : draws a filled circle (used for the bunny)
    - Boundary / clamp logic  : checking 0 ≤ col,row < GRID_SIZE before moving

Deliverable:
    A bunny (colored circle) sits on the grid and moves one tile at a time
    in response to WASD keys.  It cannot move off the board.

=============================================================================
"""

import pygame
import sys


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# --- Carried from Phase 01: grid geometry constants, unchanged -------------
GRID_SIZE      = 5
TILE_SIZE      = 100
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE
HUD_HEIGHT     = 20
WINDOW_WIDTH   = GRID_PIXEL_SIZE
WINDOW_HEIGHT  = GRID_PIXEL_SIZE + HUD_HEIGHT
FPS            = 30

# --- Carried from Phase 01: color palette, extended with bunny color -------
COLOR_BG        = (210, 235, 200)
COLOR_TILE      = (230, 245, 220)
COLOR_GRID_LINE = (160, 200, 150)

# New color for the bunny character.
COLOR_BUNNY = (255, 255, 255)   # white — classic bunny!
COLOR_BUNNY_EYE = (80, 50, 30)  # dark brown eyes


# ---------------------------------------------------------------------------
# Helper: pixel coordinates
# ---------------------------------------------------------------------------

def tile_center(col, row):
    """
    Returns the pixel (x, y) of the center of tile (col, row).

    Why a helper?
        Multiple draw functions need to convert from grid coordinates to
        pixel coordinates.  A single helper avoids repeating the formula
        and makes it trivial to adjust later (e.g., adding an offset).

    The formula:
        left edge of tile  = col * TILE_SIZE
        top edge of tile   = HUD_HEIGHT + row * TILE_SIZE
        center of tile     = left + TILE_SIZE // 2,  top + TILE_SIZE // 2
    """
    x = col * TILE_SIZE + TILE_SIZE // 2
    y = HUD_HEIGHT + row * TILE_SIZE + TILE_SIZE // 2
    return x, y


# ---------------------------------------------------------------------------
# Grid drawing
# ---------------------------------------------------------------------------

# --- Carried from Phase 01: draw_grid(), unchanged -------------------------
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
# Bunny: state and drawing
# ---------------------------------------------------------------------------

def make_bunny():
    """
    Creates and returns the bunny's initial state as a plain dictionary.

    Why a dictionary (not a class)?
        Dictionaries are the simplest Python data structure for grouping
        related values.  For a tutorial, starting with a dict keeps things
        readable before introducing classes in a later phase.
    """
    return {
        "col": GRID_SIZE // 2,   # center column  (2 for a 5×5 grid)
        "row": GRID_SIZE // 2,   # center row     (2 for a 5×5 grid)
    }


def draw_bunny(surface, bunny):
    """
    Draws the bunny as a white circle with two small dark eyes.

    pygame.draw.circle(surface, color, center, radius)
        `center` is an (x, y) pixel tuple — we use tile_center() to get it.
        `radius` is in pixels.  We make the bunny slightly smaller than the
        tile so it doesn't touch the grid lines.

    Why draw eyes?
        Even a tiny amount of character detail makes the game more appealing.
        Two small circles near the top of the larger circle read as eyes.
    """
    cx, cy = tile_center(bunny["col"], bunny["row"])
    radius = TILE_SIZE // 2 - 8   # fits inside tile with a little padding

    # Body
    pygame.draw.circle(surface, COLOR_BUNNY, (cx, cy), radius)

    # Eyes — offset slightly up and to each side
    eye_offset_x = radius // 3
    eye_offset_y = radius // 3
    eye_radius    = max(3, radius // 8)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - eye_offset_x, cy - eye_offset_y), eye_radius)
    pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + eye_offset_x, cy - eye_offset_y), eye_radius)


# ---------------------------------------------------------------------------
# Movement
# ---------------------------------------------------------------------------

def move_bunny(bunny, dcol, drow):
    """
    Attempts to move the bunny by (dcol, drow) tiles.

    Boundary checking:
        Before applying the move we calculate the destination and clamp it
        to [0, GRID_SIZE - 1].  If the destination is out of bounds we
        simply don't update the position — the bunny stays put.

    Why separate state change from key handling?
        This function only cares about direction; it doesn't know which key
        was pressed.  The event loop translates keys → directions, and this
        function applies the direction.  Keeping them separate makes it easy
        to add features (e.g., "can't move through obstacles") in one place.
    """
    new_col = bunny["col"] + dcol
    new_row = bunny["row"] + drow

    # Boundary check — do nothing if the destination is off the grid
    if 0 <= new_col < GRID_SIZE and 0 <= new_row < GRID_SIZE:
        bunny["col"] = new_col
        bunny["row"] = new_row


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 01: init, window, clock ------------------------
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock = pygame.time.Clock()

    # Initialise game state
    bunny = make_bunny()

    running = True
    while running:
        # -------------------------------------------------------------------
        # Handle events
        # -------------------------------------------------------------------
        for event in pygame.event.get():
            # --- Carried from Phase 01: quit handling ----------------------
            if event.type == pygame.QUIT:
                running = False

            # pygame.KEYDOWN fires once when a key is pressed down.
            # We use it (rather than get_pressed()) so the bunny moves
            # exactly one tile per key press — appropriate for a turn-based
            # grid game.
            elif event.type == pygame.KEYDOWN:
                # Map each WASD key to a (dcol, drow) direction delta.
                #   W → up    means row decreases (row 0 is at the top)
                #   S → down  means row increases
                #   A → left  means col decreases
                #   D → right means col increases
                if event.key == pygame.K_w:
                    move_bunny(bunny, 0, -1)
                elif event.key == pygame.K_s:
                    move_bunny(bunny, 0, +1)
                elif event.key == pygame.K_a:
                    move_bunny(bunny, -1, 0)
                elif event.key == pygame.K_d:
                    move_bunny(bunny, +1, 0)

        # -------------------------------------------------------------------
        # Draw
        # -------------------------------------------------------------------
        screen.fill(COLOR_BG)
        draw_grid(screen)
        draw_bunny(screen, bunny)

        pygame.display.flip()
        clock.tick(FPS)

    # --- Carried from Phase 01: clean shutdown -----------------------------
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 3 — The Treat: Spawning and Collection
# =============================================================================
# Next we'll add:
#   - spawn_treat()      : picks a random tile that isn't the bunny's tile
#   - draw_treat()       : renders the treat (a carrot-orange diamond shape)
#   - Collision detection: if bunny pos == treat pos → collect it
#   - Score tracking     : score increments on collection; treat respawns
#   - Text rendering     : pygame.font displays score on screen
#   - Win condition      : score >= 5 shows "You Win!" and ends the game
# =============================================================================
