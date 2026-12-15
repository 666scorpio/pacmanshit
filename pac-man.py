"""Launch the game with a commented JSON configuration."""

import sys

import pygame


def main() -> int:
    """Report startup failures and always release SDL resources."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 1
    try:
        from pacman.models.config_parser import ConfigParser
        from pacman.ui.gameMonitor import GameMonitor

        config = ConfigParser(sys.argv[1]).parse()
        pygame.display.init()
        pygame.font.init()
        GameMonitor(config).run()
    except ImportError as error:
        print(f"Import failed: {error}", file=sys.stderr)
        if error.name == "mazegenerator":
            print("Install the assigned A-Maze-ing wheel in this Python "
                  "environment. See README.md.", file=sys.stderr)
        return 1
    except (OSError, ValueError, pygame.error, RecursionError) as error:
        print(f"Game error: {error}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error occurred: {e}")
        return 1
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
