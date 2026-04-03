"""
=============================================================================
PHASE 1 — Drawing the 5×5 Grid
=============================================================================

What this phase adds:
    We replace the plain background with a proper 5×5 tile grid.  Two new
    constants (GRID_SIZE and TILE_SIZE) define the board layout, and the
    window size is calculated from them so that changing a single number
    automatically adjusts everything.  A draw_grid() function uses
    pygame.draw.rect() to paint each tile, then pygame.draw.line() to draw
    the border lines on top.  This establishes the pixel ↔ grid coordinate
    system every future phase depends on.

New Pygame concepts introduced this phase:
    - pygame.draw.rect()     : draws a filled or outlined rectangle
    - pygame.draw.line()     : draws a straight line between two points
    - Pixel ↔ grid coords    : (col * TILE_SIZE, row * TILE_SIZE)
    - Constants-driven layout: window size derived from grid constants

Deliverable:
    A window shows a clean 5×5 grid of tiles with visible borders.
    Resizing constants automatically adjusts the whole layout.

=============================================================================
"""

import pygame
import sys


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Grid dimensions — change these two values and everything else adapts.
GRID_SIZE = 5          # number of tiles in each direction (5 × 5 board)
TILE_SIZE = 100        # width and height of each tile in pixels

# The playing-field area is exactly GRID_SIZE tiles wide/tall.
GRID_PIXEL_SIZE = GRID_SIZE * TILE_SIZE   # 500 px

# We add a small margin at the top for the HUD (score, timer, etc.) that
# will appear in later phases.  For now it's just extra breathing room.
HUD_HEIGHT = 20

WINDOW_WIDTH  = GRID_PIXEL_SIZE
WINDOW_HEIGHT = GRID_PIXEL_SIZE + HUD_HEIGHT

FPS = 30

# ---- Colors ----------------------------------------------------------------
COLOR_BG        = (210, 235, 200)   # sage green — window background / HUD area
COLOR_TILE      = (230, 245, 220)   # lighter green — tile fill
COLOR_GRID_LINE = (160, 200, 150)   # slightly darker — tile borders


# ---------------------------------------------------------------------------
# Grid drawing
# ---------------------------------------------------------------------------

def draw_grid(surface):
    """
    Paints every tile and then draws grid lines over the top.

    Why two passes?
        First we fill every tile rectangle with a solid color so we have a
        clean, uniform background.  Then we draw lines on top so the borders
        sit cleanly on the edges, regardless of rounding.

    Coordinate system refresher:
        Grid position (col, row) maps to the top-left pixel corner at
        (col * TILE_SIZE, HUD_HEIGHT + row * TILE_SIZE).
        HUD_HEIGHT pushes the grid down so the HUD band sits above it.

    pygame.draw.rect(surface, color, rect)
        `rect` is a (left, top, width, height) tuple — or a pygame.Rect.
        Drawing with width=0 (default) fills the rectangle.

    pygame.draw.line(surface, color, start_pos, end_pos, width=1)
        Draws a single-pixel-wide line between two (x, y) points.
    """

    # --- Pass 1: fill each tile with the tile background color -------------
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            # Calculate the pixel rectangle for this tile.
            tile_rect = pygame.Rect(
                col * TILE_SIZE,           # left edge
                HUD_HEIGHT + row * TILE_SIZE,  # top edge (below HUD band)
                TILE_SIZE,                 # width
                TILE_SIZE,                 # height
            )
            pygame.draw.rect(surface, COLOR_TILE, tile_rect)

    # --- Pass 2: draw horizontal and vertical grid lines -------------------
    for i in range(GRID_SIZE + 1):  # +1 because we need a line after the last tile too
        # Horizontal line across the full grid width
        y = HUD_HEIGHT + i * TILE_SIZE
        pygame.draw.line(
            surface,
            COLOR_GRID_LINE,
            (0, y),                    # start: left edge
            (GRID_PIXEL_SIZE, y),      # end:   right edge
        )

        # Vertical line down the full grid height
        x = i * TILE_SIZE
        pygame.draw.line(
            surface,
            COLOR_GRID_LINE,
            (x, HUD_HEIGHT),                       # start: top of grid
            (x, HUD_HEIGHT + GRID_PIXEL_SIZE),     # end:   bottom of grid
        )


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def main():
    # --- Carried from Phase 00: pygame init, window, clock -----------------
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Bunny Burrow")
    clock = pygame.time.Clock()

    running = True
    while running:
        # --- Carried from Phase 00: event loop / quit handling -------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Draw ----------------------------------------------------------
        # Clear to background first; then draw the grid on top.
        screen.fill(COLOR_BG)
        draw_grid(screen)

        pygame.display.flip()
        clock.tick(FPS)

    # --- Carried from Phase 00: clean shutdown -----------------------------
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 2 — The Bunny: Drawing and WASD Movement
# =============================================================================
# Next we'll add:
#   - A `bunny` dict holding (col, row) grid position, starting at (2, 2)
#   - draw_bunny() — renders a colored circle on the bunny's tile
#   - KEYDOWN event handling for W/A/S/D → move the bunny one tile
#   - Boundary clamping so the bunny can't leave the grid
# =============================================================================
