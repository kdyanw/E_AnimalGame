"""
=============================================================================
PHASE 0 — Getting Pygame Installed and Running
=============================================================================

What this phase adds:
    The absolute minimum needed to open a Pygame window, display a colored
    background, and close the window cleanly. This establishes the core
    "game loop" pattern that every subsequent phase will build on: handle
    events → update state → draw → repeat. Nothing moves yet; we're just
    proving that Pygame is installed and the scaffolding works.

New Pygame concepts introduced this phase:
    - pygame.init()               : initialises all Pygame subsystems
    - pygame.quit()               : gracefully shuts them down
    - pygame.display.set_mode()   : creates the OS window
    - pygame.display.set_caption(): sets the title-bar text
    - pygame.event.get()          : drains the OS event queue each frame
    - pygame.display.flip()       : pushes the drawn frame to the screen
    - pygame.time.Clock           : caps the frame rate so the game loop
                                    runs at a predictable speed

Deliverable:
    A window opens, shows a colored background, has a title bar that says
    "Bunny Burrow," and can be closed cleanly.

=============================================================================
"""

# pygame is the library that gives us a window, drawing tools, input
# handling, and a clock.  Install it with: pip install pygame
import pygame
import sys


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
# Using named constants instead of bare numbers means changing the window
# size in one place updates everything that depends on it.

WINDOW_WIDTH  = 520   # pixels wide  (will grow with the grid in Phase 1)
WINDOW_HEIGHT = 520   # pixels tall
FPS           = 30    # frames per second — 30 is plenty for a turn-based game

# Colors are plain RGB tuples.  We define them once here so every draw call
# can use the name instead of a mystery number.
COLOR_BG    = (210, 235, 200)   # soft sage green — a meadow feel
COLOR_TITLE = (80,  50,  30)    # dark brown, used later for text


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------
# Wrapping everything in a function (rather than running at module level)
# is good practice: it keeps the global namespace clean and makes the code
# easier to import or test later.

def main():
    # -----------------------------------------------------------------------
    # Initialisation
    # -----------------------------------------------------------------------
    # pygame.init() starts all of Pygame's internal subsystems (display,
    # sound, fonts, joystick, …).  You must call this before using almost
    # any other Pygame function.
    pygame.init()

    # pygame.display.set_mode() creates the OS window and returns a Surface
    # object.  The Surface is the canvas we draw on each frame.
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

    # set_caption() puts text in the OS title bar.
    pygame.display.set_caption("Bunny Burrow")

    # pygame.time.Clock tracks real-world time and lets us limit how fast
    # the game loop runs.  Without a clock the loop would spin as fast as
    # the CPU allows — wasteful and inconsistent.
    clock = pygame.time.Clock()

    # -----------------------------------------------------------------------
    # Game loop
    # -----------------------------------------------------------------------
    # This is THE central pattern in every Pygame (and most game-engine)
    # program.  It runs continuously until the player closes the window.
    #
    # Each iteration ("frame") has three responsibilities:
    #   1. Handle events  — read what the player (or OS) just did
    #   2. Update state   — change game variables based on those events
    #   3. Draw           — render the current state to the screen
    #
    # The clock.tick() call at the end of the loop sleeps just long enough
    # to keep each frame at the target FPS.

    running = True  # set to False to break the loop and exit

    while running:
        # -------------------------------------------------------------------
        # 1. Handle events
        # -------------------------------------------------------------------
        # pygame.event.get() returns a list of all events that happened since
        # the last call.  We iterate over them and react to each one.
        for event in pygame.event.get():

            # QUIT fires when the player clicks the window's close button
            # (or presses Alt+F4 on Windows, Cmd+Q on Mac, etc.).
            if event.type == pygame.QUIT:
                running = False  # signal the loop to stop after this frame

        # -------------------------------------------------------------------
        # 2. Update state
        # -------------------------------------------------------------------
        # Nothing to update yet — there is no game state beyond "running".
        # Phase 2 onwards will update bunny position, score, timer, etc. here.

        # -------------------------------------------------------------------
        # 3. Draw
        # -------------------------------------------------------------------
        # screen.fill() paints every pixel of the surface one solid color.
        # This must happen at the start of drawing each frame; otherwise old
        # frames "bleed through" and you get a smearing effect.
        screen.fill(COLOR_BG)

        # pygame.display.flip() takes everything we just drew on `screen`
        # and pushes it to the real monitor.  Before flip() the player sees
        # nothing; after flip() they see the new frame.
        pygame.display.flip()

        # clock.tick(FPS) sleeps until the frame has taken at least 1/FPS
        # seconds.  This keeps the game running at our target frame rate.
        clock.tick(FPS)

    # -----------------------------------------------------------------------
    # Shutdown
    # -----------------------------------------------------------------------
    # pygame.quit() tells Pygame to release its resources (display, audio,
    # etc.).  sys.exit() then terminates the Python process cleanly.
    pygame.quit()
    sys.exit()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
# The `if __name__ == "__main__"` guard means this code only runs when the
# file is executed directly (python phase_00.py), not when it is imported
# by another module.  A good habit for every Python script.
if __name__ == "__main__":
    main()


# =============================================================================
# COMING UP IN PHASE 1 — Drawing the 5×5 Grid
# =============================================================================
# Next we'll add:
#   - GRID_SIZE and TILE_SIZE constants that define the board layout
#   - A draw_grid() function using pygame.draw.rect() and pygame.draw.line()
#   - Pixel ↔ grid coordinate conversion (col * TILE_SIZE, row * TILE_SIZE)
#   - The window will resize to fit the grid exactly
# =============================================================================
