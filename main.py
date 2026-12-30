"""Start the game:  python main.py  [--debug]"""

import logging
import sys

from game.app import DollApp

if __name__ == "__main__":
    verbose = "--debug" in sys.argv
    logging.basicConfig(level=logging.DEBUG if verbose else logging.WARNING,
                        format="%(levelname)s %(name)s: %(message)s")
    DollApp(show_overlay=verbose).run()
