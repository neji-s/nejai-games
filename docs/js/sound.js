// Plays one sound at a time. Browsers only allow sound after the first tap or key press.

export class Sound {
  constructor() {
    this.files = {};
    this.context = null;
    this.source = null;
    this.wanted = null;
  }

  /** Fetch every clip early, so the first cheer isn't late. */
  load(names) {
    for (const name of names) {
      this.files[name] = fetch(`sounds/${name}.mp3`).then(r => {
        if (!r.ok) throw new Error(r.statusText);
        return r.arrayBuffer();
      }).catch(() => null);
    }
  }

  /** Call from a tap or key press. Returns true the first time sound becomes possible. */
  unlock() {
    if (this.context) {
      if (this.context.state !== 'running') this.context.resume().catch(() => {});
      return false;
    }
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return false;
    this.context = new Context();
    this.context.resume().catch(() => {});
    for (const name of Object.keys(this.files)) {
      // The callback form also works in older versions of Safari.
      this.files[name] = this.files[name].then(data => data && new Promise(done => this.context.decodeAudioData(data, done, () => done(null))));
    }
    return true;
  }

  async play(name, offset = 0) {
    this.stop();
    if (!this.context) return;
    const ticket = this.wanted = {}, asked = performance.now();
    const clip = await this.files[name];
    if (this.wanted !== ticket || !clip) return;
    const start = offset + (performance.now() - asked) / 1000;
    if (start >= clip.duration) return;
    const gain = this.context.createGain(), source = this.context.createBufferSource();
    source.buffer = clip;
    source.connect(gain).connect(this.context.destination);
    source.start(0, start);
    this.source = source;
    this.gain = gain;
  }

  stop() {
    this.wanted = null;
    if (!this.source) return;
    // A very short fade avoids a click.
    const now = this.context.currentTime;
    this.gain.gain.setValueAtTime(1, now);
    this.gain.gain.linearRampToValueAtTime(0, now + .04);
    this.source.stop(now + .05);
    this.source = null;
  }
}
