Please read the file `bunny_burrow_plan.md` in this repository. That document is your single source of truth. It describes a 10-phase build plan for a Pygame game called Bunny Burrow. Your job is to work through every phase in order and implement it exactly as described.

## How to structure the files

Each phase gets its own standalone Python file named `phase_XX.py` (e.g. `phase_00.py`, `phase_01.py`, etc.). Every file must be fully runnable on its own — a developer should be able to run `python phase_03.py` and get the complete working game as it exists at the end of Phase 3, with no imports from other phase files.

However — and this is important — the *code itself* inside each file should be assembled from the previous phase's logic plus the new additions. Copy and carry forward everything that still applies, refactor it cleanly, and add the new phase's features on top. Think of it as a clean rewrite each time, not a pile of patches.

## Commenting philosophy — this is the heart of the exercise

These files are a tutorial for a developer who is new to Pygame. Your comments are the lesson. Follow these rules strictly:

1. **New code gets rich comments.** Any function, block, or concept that is being introduced for the first time in this phase should have a comment above it that explains: what it does, *why* it exists, and which Pygame concept or API it demonstrates. Write as if you are a patient teacher.

2. **Carried-over code gets a light touch.** Code that came from a previous phase should have a single short comment that says where it came from and why it's still here, but does not re-explain it in detail. For example:
   `# --- Carried from Phase 01: grid drawing logic, unchanged ---`
   or
   `# --- From Phase 02: bunny position and movement, lightly refactored to support boundary checking added in Phase 03 ---`
   This tells the reader "you already learned this — trust it and move on."

3. **At the top of every file**, include a header block comment that contains:
   - The phase number and name
   - A one-paragraph plain-English summary of what this phase adds
   - A bullet list of the new Pygame concepts introduced in this phase
   - The deliverable statement (copy it from the plan)

4. **At the bottom of every file**, include a short footer comment block that previews what Phase N+1 will add (except on the final phase).

## Refactoring guidance

When you carry code forward, do not just copy-paste blindly. If a previous phase's code needs to be adjusted to accommodate the new phase (for example, the movement function needs an extra parameter, or a helper needs to be extracted to be shared), make that refactor clearly and note it in a comment. Clean code is part of the tutorial.

## Git discipline

After completing each phase file and confirming it is correct and runnable, make an atomic commit directly to main. Commit message format:

`phase-XX: <short description of what this phase adds>`

Examples:
- `phase-00: pygame window opens and closes cleanly`
- `phase-03: treat collection, score display, and win condition`
- `phase-08: enemy AI and power treat mechanic`

Do not batch phases together. One phase = one commit.

## Order of operations for each phase

1. Read the phase description in `bunny_burrow_plan.md` carefully before writing any code.
2. Identify what is new vs. what is carried forward.
3. Write the file, applying the commenting rules above.
4. Run the file and confirm it behaves as the deliverable statement describes.
5. Fix any issues.
6. Commit.
7. Move to the next phase.

Work through all ten phases (Phase 0 through Phase 10) without stopping to ask for confirmation between phases. If you encounter an ambiguity in the plan, make a reasonable creative decision that fits the spirit of the design, note it in a code comment, and keep moving.

Begin now with Phase 0.