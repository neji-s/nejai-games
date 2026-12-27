"""Away Days | Run with Python 3 and Tkinter.

This file starts the game. The game itself is in the awaydays folder beside it."""
from pathlib import Path

if __name__=='__main__':
    if not Path(__file__).resolve().with_name('awaydays').is_dir():
        raise SystemExit('Away Days needs the awaydays folder beside away_days.py. '
                         'Download the whole repository, not just this file.')
    from awaydays.interface import main
    main()
