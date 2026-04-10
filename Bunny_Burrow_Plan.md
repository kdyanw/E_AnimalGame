# 🐰 Bunny Burrow — Pygame Build Plan
### A Step-by-Step Tutorial Roadmap for Evie & Team

---

## How to Use This Document

Each phase below builds on the one before it. Every phase ends with a **Deliverable** — a working, playable version of the game that does something new. The goal is that at no point do you have a broken game; you always have something that runs, and each step just makes it richer.

---

## Phase 0 — Getting Pygame Installed and Running

**What you're learning:** How to set up a Pygame project from scratch and display a window.

### Steps:
1. Install Python if you haven't already (Python 3.10+ recommended).
2. Install Pygame using pip: `pip install pygame`.
3. Create a new file called `bunny_burrow.py`.
4. Write the minimal Pygame "hello world" — open a window, set a title, fill it with a background color, and enter a game loop that listens for the quit event.
5. Understand the **game loop**: the core pattern of `while running → handle events → update state → draw → repeat`.

### Concepts introduced:
- `pygame.init()` and `pygame.quit()`
- `pygame.display.set_mode()` — creating a window
- The event loop (`pygame.event.get()`)
- `pygame.display.flip()` — refreshing the screen each frame
- `pygame.time.Clock` — controlling frame rate (FPS)

### ✅ Deliverable:
A window opens, shows a colored background, has a title bar that says "Bunny Burrow," and can be closed cleanly.

---

## Phase 1 — Drawing the 5×5 Grid

**What you're learning:** How to use Pygame's drawing functions to lay out a tile-based grid.

### Steps:
1. Define constants for your grid: `GRID_SIZE = 5`, `TILE_SIZE = 100` (pixels per tile), and calculate the total window size from those.
2. Write a `draw_grid()` function that draws the grid lines using `pygame.draw.rect()` or `pygame.draw.line()`.
3. Think about your coordinate system: grid position `(col, row)` maps to pixel position `(col * TILE_SIZE, row * TILE_SIZE)`.
4. Give each tile a light background color so the grid is clearly visible.

### Concepts introduced:
- `pygame.draw.rect()` — drawing rectangles (tiles)
- `pygame.draw.line()` — drawing grid lines
- Pixel vs. grid coordinates and how to convert between them
- Using constants to keep your layout flexible

### ✅ Deliverable:
A window shows a clean 5×5 grid of tiles with visible borders. Resizing constants automatically adjusts the whole layout.

---

## Phase 2 — The Bunny: Drawing and WASD Movement

**What you're learning:** Representing a game object, drawing it on the grid, and responding to keyboard input.

### Steps:
1. Create a `bunny` dictionary (or simple class) to hold the bunny's `(col, row)` grid position. Start it in the center: `(2, 2)`.
2. Write a `draw_bunny()` function that draws a colored circle (or simple rectangle) on the tile matching the bunny's grid position.
3. In the event loop, listen for `KEYDOWN` events and map W/A/S/D to grid direction changes: W = up (row - 1), S = down (row + 1), A = left (col - 1), D = right (col + 1).
4. Add boundary checking — the bunny should not be able to move off the grid.

### Concepts introduced:
- `pygame.KEYDOWN` and `event.key` for keyboard handling
- `pygame.K_w`, `pygame.K_a`, etc. — key constants
- Keeping game state (position) separate from drawing logic
- Boundary/clamp logic

### ✅ Deliverable:
A bunny (colored shape) sits on the grid and moves one tile at a time in response to WASD keys. It cannot move off the board.

---

## Phase 3 — The Treat: Spawning and Collection

**What you're learning:** Placing a second object on the grid, detecting collision, and updating score.

### Steps:
1. Write a `spawn_treat()` function that picks a random `(col, row)` position on the grid. Make sure it doesn't spawn on top of the bunny.
2. Draw the treat on the grid — use a different color or shape (a small star, diamond, or carrot-colored rectangle).
3. After every move, check if the bunny's position equals the treat's position — this is your **collision detection**.
4. When they match: increment `score` by 1, respawn the treat at a new random location, and leave the bunny where it is.
5. Display the current score on screen using `pygame.font` (text rendering).
6. When `score` reaches 5, show a "You Win!" message and stop the game (or loop back to start).

### Concepts introduced:
- `random.randint()` for random placement
- Simple grid-based collision detection (position equality)
- `pygame.font.SysFont()` and `font.render()` for text
- `pygame.Surface.blit()` — drawing text/images onto the screen
- Basic win condition

### ✅ Deliverable:
The game is fully playable in its simplest form: bunny moves, reaches the treat, earns a point, treat respawns, 5 points = win. This is Evie's original game, now running in Pygame.

---

## Phase 4 — The Timer (Priority 1 for Evie)

**What you're learning:** Using Pygame's clock system to create time pressure and a penalty mechanic.

### Steps:
1. Introduce a `time_limit` constant (e.g., 10 seconds per treat).
2. Track when the current treat spawned using `pygame.time.get_ticks()` — this gives elapsed milliseconds since the game started.
3. Each frame, calculate how much time has passed since the treat spawned. If it exceeds `time_limit`, trigger the penalty.
4. The penalty: lose 1 point (score can go negative), respawn the treat, and reset the timer.
5. Add a **lose condition**: if score drops to -3 (or some threshold), show "Game Over!"
6. Display a visual countdown — a shrinking bar across the top of the screen is a clean, readable approach. Use `pygame.draw.rect()` with a width that scales proportionally to remaining time.

### Concepts introduced:
- `pygame.time.get_ticks()` — frame-independent time tracking
- Progress/timer bars using scaled rectangles
- Penalty mechanics and a lose condition
- Updating game state based on elapsed time (not just player input)

### ✅ Deliverable:
A timer bar is visible on screen. If the bunny doesn't reach the treat in time, the score drops. Too many misses and the game ends in defeat.

---

## Phase 5 — Obstacles (Priority 2 for Evie)

**What you're learning:** Adding impassable tiles to the grid that make navigation more strategic.

### Steps:
1. Define a set of obstacle positions — a list of `(col, row)` coordinates that are blocked.
2. Write an `is_obstacle(col, row)` helper function.
3. When drawing the grid, draw obstacle tiles in a distinct style (a different color, or a rabbit-themed image — see note below on images).
4. In the movement logic, before updating the bunny's position, check `is_obstacle()`. If the destination is an obstacle, don't move there.
5. When spawning the treat, make sure it doesn't spawn on an obstacle either.
6. Decide on your obstacle layout strategy: hard-coded positions for now, or randomized at game start (leaving at least one valid path to any treat position — this is important to prevent unwinnable states!).

### Note on rabbit-themed art:
When you're ready to add images (carrots, rabbit heads, etc.), Pygame uses `pygame.image.load()` to bring in PNG files and `pygame.transform.scale()` to resize them to fit your tile size. For now, colored rectangles work perfectly.

### Concepts introduced:
- Game state as a set/list of blocked positions
- Pre-movement validation ("can I move here?")
- Ensuring valid game states when spawning objects
- (Optional) `pygame.image.load()` and `blit()` for tile art

### ✅ Deliverable:
The grid now contains obstacles (visually distinct tiles) that the bunny cannot move through. The treat never spawns on an obstacle. The game is now meaningfully harder to navigate.

---

## Phase 6 — Level System (Priority 3 for Evie)

**What you're learning:** Structuring your game so that complexity can increase in stages.

### Overview of the 5 levels planned:

| Level | Name | What's New |
|-------|------|------------|
| 1 | Tutorial | No obstacles, just moving treat. Learn the controls. |
| 2 | The Maze | Obstacles are added. Navigate around them. |
| 3 | Competition | A second AI mover also tries to reach the treat first. |
| 4 | Danger | An enemy that tries to catch the bunny (tag = game over). |
| 5 | Everything | All of the above, plus power treats. |

### Steps:
1. Introduce a `current_level` variable.
2. Wrap your game logic in level-aware conditions: `if current_level >= 2: draw and apply obstacles`.
3. Decide how you advance levels — either automatically after winning (reaching 5 points), or via a level select screen.
4. Create a simple **Level Complete** screen between levels using text rendering.
5. For each level transition, reset relevant state (bunny position, score, timer) while keeping the new level's features active.

### Concepts introduced:
- Game state machines (menu → playing → level complete → next level)
- Conditional feature activation based on game state
- Screen transitions using fill + text + wait for keypress

### ✅ Deliverable:
The game launches into Level 1 (clean and easy). Reaching 5 points advances to Level 2, which adds obstacles. The scaffolding is in place to keep adding levels.

---

## Phase 7 — Competition AI (Level 3 Feature)

**What you're learning:** Adding a simple AI opponent that moves toward the treat.

### Steps:
1. Add a `competitor` object with its own grid position, starting in a corner.
2. Each turn (or on a timer), move the competitor one step closer to the treat using simple pathfinding. The simplest approach: compare competitor position to treat position, and move in whichever axis has the greater difference (no diagonal moves). This is called **greedy movement**.
3. If the competitor reaches the treat first: it "eats" it, the treat respawns, and optionally the player loses a point or just misses the chance to earn one.
4. Draw the competitor in a distinct color.
5. Tune the competitor's speed so it feels challenging but fair — moving it every 2–3 player moves works well for this.

### Concepts introduced:
- Simple AI / greedy pathfinding
- Turn-based vs. real-time AI movement (using a move counter)
- Multiple moving objects on the same grid
- Competitive collision (competitor reaches treat before player)

### ✅ Deliverable:
Level 3 now has a second character racing the bunny to the treat. The game requires the player to think about speed and positioning.

---

## Phase 8 — The Enemy (Level 4 Feature)

**What you're learning:** Adding a threat that ends the game on contact — and introducing power treats.

### Steps:
1. Add an `enemy` object that also moves toward the *bunny* (not the treat) using the same greedy movement logic.
2. After every move, check if the enemy's position equals the bunny's position. If so: Game Over.
3. **Power Treats:** Introduce a second type of treat that occasionally spawns (maybe 1 in 5 spawns). It looks different (a special color or star shape). When the bunny collects it, activate "powered up" mode for a few seconds.
4. During powered up mode: if the bunny moves onto the enemy's tile, the enemy is defeated (respawns in a corner) instead of the game ending. Draw the enemy differently (flashing, or a scared color) to signal vulnerability. Use `pygame.time.get_ticks()` to track how long the power is active.
5. This mechanic is directly inspired by Pac-Man's power pellets — feel free to say so in your code comments!

### Concepts introduced:
- Multiple AI objects with different targets (treat-chaser vs. bunny-chaser)
- Game-ending collision vs. point-earning collision
- Timed power-up states
- Visual feedback for temporary game states (flashing sprites)

### ✅ Deliverable:
Level 4 and 5 have a dangerous enemy. Power treats appear occasionally. Collecting one gives a brief window to turn the tables on the enemy.

---

## Phase 9 — Animal Selection Screen (Bonus Feature)

**What you're learning:** Building a simple menu/selection screen before gameplay starts.

### Steps:
1. Create a `SELECTING` game state that shows before `PLAYING`.
2. Display 2–4 animal options as colored icons or labeled buttons on screen.
3. Use mouse click detection (`pygame.MOUSEBUTTONDOWN` + checking if the click position overlaps a button rectangle) to let the player pick their character.
4. Store the selection and use it to determine which color/image to use when drawing the player character.
5. Add a "Press any key to start" prompt to transition into the game.

### Concepts introduced:
- Mouse input: `pygame.MOUSEBUTTONDOWN` and `event.pos`
- Hit-testing: checking if a point is inside a rectangle (`rect.collidepoint()`)
- Pre-game menu states
- Parameterizing the player's appearance

### ✅ Deliverable:
At launch, the player sees an animal selection screen. They click their choice, then the game begins with their chosen character.

---

## Phase 10 — Polish, Sound, and Visual Upgrades

**What you're learning:** The finishing touches that make a game feel complete.

### Steps:
1. **Sounds:** Use `pygame.mixer` to load and play short audio clips — a happy sound on collect, a sad sound on timer fail, a game over jingle.
2. **Animations:** On treat collection, briefly flash the tile or show a particle effect (just a quick expanding circle using `pygame.draw.circle()` with increasing radius over a few frames).
3. **Real art:** Replace colored rectangles with small PNG images for the bunny, treats, obstacles (carrots!), and enemy. Use `pygame.image.load()` and `pygame.transform.scale()`.
4. **High score:** Track the best score across playthroughs by saving it to a simple text file (`open()` / `write()` / `read()`). Display it on the win/lose screen.
5. **Bunny Burrows (Portals):** Mark two tiles as portals. When the bunny steps onto one, it teleports to the other. Visually connect them with matching colors. This uses the same movement interception pattern as obstacles.

### Concepts introduced:
- `pygame.mixer.Sound` and `.play()`
- Frame-based animation using a counter
- File I/O for persistent high scores
- Portal/warp mechanics as a special case of movement interception

### ✅ Deliverable:
The game sounds and looks great. It has music/effects, real art or at minimum polished placeholder art, a high score display, and the optional Bunny Burrow portal mechanic.

---

## Summary: The Build Order at a Glance

```
Phase 0 → Window opens
Phase 1 → Grid appears
Phase 2 → Bunny moves
Phase 3 → Treat collects, score works, you can win ← Evie's original game
Phase 4 → Timer + lose condition ← Evie's Priority 1
Phase 5 → Obstacles ← Evie's Priority 2
Phase 6 → Level structure ← Evie's Priority 3
Phase 7 → Competitor AI (Level 3)
Phase 8 → Enemy + Power Treats (Levels 4 & 5)
Phase 9 → Animal selection screen
Phase 10 → Sound, art, portals, polish
Phase 11 → Animation
```

---

## A Note on "Limited Moves" (The Deferred Idea)

The whiteboard captured this idea but flagged it as lower priority — and for good reason. With a timer already creating pressure, adding a move limit on top risks making the game feel punishing rather than fun. If you do revisit it, the cleanest implementation would be to add it as an *optional* mechanic in specific levels (perhaps a bonus challenge mode), not as a core rule.

---

*Built with 🥕 for Evie and team. Good luck — Bunny Burrow is going to be adorable.*
Thank you Dr. Evert and Class!