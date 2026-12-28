"""Match sounds, played by whatever the operating system provides."""
import shutil
import subprocess
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent/'data'/'sounds'  # Made by tools/make_sounds.py.


def slug(tier):
    """The part of a file name that stands for a tier. None is a miss."""
    return tier.lower().replace(' ','-') if tier else 'miss'


class MatchSound:
    """Plays one sound at a time. A new one cuts off the last."""

    def __init__(self):
        self.enabled = True
        self.process = None
        self.player = next((shutil.which(p) for p in ('afplay','paplay','aplay') if shutil.which(p)),None)
        self.windows = sys.platform == 'win32'
        self.available = bool(self.player or self.windows)

    def stop(self):
        try:
            if self.windows:
                import winsound
                winsound.PlaySound(None,0)
            elif self.process is not None and self.process.poll() is None:
                self.process.terminate()
                self.process.wait(timeout=.2)
        except (OSError,RuntimeError,subprocess.TimeoutExpired):
            pass

    def play(self,key):
        if not self.enabled or not self.available:
            return
        path=str(FOLDER/(key+'.wav'))
        try:
            self.stop()
            if self.windows:
                import winsound
                winsound.PlaySound(path,winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
            else:
                self.process=subprocess.Popen([self.player,path],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except (OSError,RuntimeError,ImportError):
            self.available=False
