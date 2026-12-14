# Acceptance record — 2026-12-14

Local checks used Linux x86_64, Python 3.12.3 and Pygame 2.6.1.
Temporary test programs and score files were kept outside the submission.

| Scenario | Method and result |
|---|---|
| Code quality | Passed make lint and make lint-strict across 21 source files |
| Config recovery | Missing file, malformed JSON, non-object and invalid lives returned defaults |
| Maze generation | Two starts agreed on level one and differed on every later sample level |
| Generator error | Injected first-call failure recovered with 10 by 10 dimensions |
| Replacement package | Import path simulation selected the external module before the bundled fallback |
| Navigation | Rendered menu, instructions, highscores and pause. Escape and resume returned to the expected screen |
| Defeat | Three forced contacts, a separate expired timer and lethal contact on the last dot all produced game over |
| Victory | Automated legal steps collected all dots across ten levels with ghost movement and contact disabled. Score reached 56,460 |
| Cheats | Tested freeze, life, speed and ten level skips through victory |
| Persistence | Rejected empty name, recovered malformed and deeply nested files, ranked 12 entries, reloaded the winning score |
| Packaging | Installed wheel into a temporary directory, drew gameplay through its entry point and exited. Extracted Linux binary stayed running through a five-second headless startup check |

## Remaining manual checks

1. Run with the evaluator's installed generator, then play with active ghosts.
   Check pursuit, edible behavior, respawn and responsiveness with the keyboard.
2. Confirm 42 logins, graphics compatibility and acceptance of the retained spawn positions.
3. Verify asset distribution rights, upload the private free Linux release
   to itch.io and retest the download from the reviewer's environment.
