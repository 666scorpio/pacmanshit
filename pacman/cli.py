"""Launch the game with a commented JSON configuration."""

import sys
from pathlib import Path

import pygame

from pacman.models.config_parser import ConfigParser
from pacman.ui.gameMonitor import GameMonitor


def main() -> int:
    """Report startup failures and always release SDL resources."""
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        sys.argv.append(str(Path(sys.executable).with_name("config.json")))
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 1
    try:
        config = ConfigParser(sys.argv[1]).parse()
        pygame.display.init()
        pygame.font.init()
        GameMonitor(config).run()
    except (OSError, ValueError, pygame.error, RecursionError) as error:
        print(f"Game error: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())

