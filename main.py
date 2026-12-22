"""Space Fractions entry point.

Run with: python main.py
Opens the game window (intro screen first).
"""

from __future__ import annotations

import os
import sys


def main() -> None:
    from space_fractions.ui.app import SpaceFractionsApp

    db_path = os.environ.get("SPACE_FRACTIONS_DB", None)
    app = SpaceFractionsApp(db_path=db_path)
    app.run()


if __name__ == "__main__":
    sys.exit(main())
