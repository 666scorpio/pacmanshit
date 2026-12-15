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

## December 15 verification

The December 14 rows describe the earlier build. The current release
uses the installed wheel without a vendor fallback. Its source entry
point is `pac-man.py`, which calls the same function as `main.py`.

Results from a clean export of the staged files on Linux x86_64 with
Python 3.13.13 and Pygame 2.6.1

- The wheel hash matched `uv.lock`. Offline installation from the uv cache
  and mandatory lint checks passed across 17 Python files.
- Headless checks passed for launcher startup and exit, menus, pause,
  timeout, victory via ten level skips and top-ten score persistence.
- The Linux ZIP passed integrity checks. Its configuration matched the
  sample and the extracted binary ran headlessly until the five-second
  test timeout.

## Remaining manual checks

1. Run with the evaluator's installed generator, then play with active ghosts.
   Check pursuit, edible behavior, respawn and responsiveness with the keyboard.
2. Confirm 42 logins and the retained ghost positions adjacent to the corners.
3. Verify asset distribution rights, upload the private free Linux release
   to itch.io and retest the download from the reviewer's environment.
