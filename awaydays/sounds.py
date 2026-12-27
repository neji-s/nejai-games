"""Match sounds, played by whatever the operating system provides."""
import base64
import shutil
import subprocess
import sys
import tempfile
import wave
import zlib
from pathlib import Path

from .sound_clips import SAMPLES


class MatchSound:
    def __init__(self):
        self.enabled = True
        self.process = None
        self.folder = None
        self.files = {}
        self.player = next((shutil.which(p) for p in ('afplay','paplay','aplay') if shutil.which(p)),None)
        self.windows = sys.platform == 'win32'
        self.available = bool(self.player or self.windows)

    def prepare(self):
        import struct
        self.folder = tempfile.TemporaryDirectory(prefix='away-days-')
        decode = [struct.pack('<h',int((i-128)*abs(i-128)*1.95)) for i in range(256)]
        clips = {key:b''.join(decode[i] for i in zlib.decompress(base64.b64decode(data)))
                 for key,data in SAMPLES.items()}
        def save(key, data):
            path = str(Path(self.folder.name)/(key+'.wav'))
            with wave.open(path,'wb') as wav:
                wav.setparams((1,2,16000,0,'NONE','not compressed'))
                wav.writeframes(data)
            self.files[key] = path
        crowd = clips['crowd']
        whistle = clips['whistle']
        short = crowd[:25600]
        fade = b''.join(struct.pack('<h',int(v*(1-i/3200)))
                        for i,(v,) in enumerate(struct.iter_unpack('<h',short[-6400:])))
        save('goal',short[:-6400]+fade)
        save('streak',crowd)
        save('start',whistle)
        save('miss',clips['miss'])
        save('finish',whistle+bytes(2400)+whistle)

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
        try:
            if not self.files:
                self.prepare()
            self.stop()
            if self.windows:
                import winsound
                winsound.PlaySound(self.files[key],winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
            else:
                self.process=subprocess.Popen([self.player,self.files[key]],stdout=subprocess.DEVNULL,
                                              stderr=subprocess.DEVNULL)
        except (OSError,RuntimeError,ImportError,wave.Error):
            self.available=False

    def close(self):
        self.stop()
        if self.folder:
            self.folder.cleanup()
