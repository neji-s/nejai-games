// The home screen's away day: front door, train, pub, turnstile, away end, goal.
// Matches awaydays/journey.py, and widens or narrows to suit the screen.
//
// Everything is worked out from the time since the journey began. World positions are in pixels and
// the fan always walks to the right.
import {
  INK, WHITE, SKINS, sin, cos, abs, min, max, PI, clamp, smooth, range, blend, readable, randomness, poly, blob, line, box, oval, text, measure, fit,
} from './draw.js';
import { Player } from './stage.js';

const FLOOR = 430, BASE = 462;           // The street is at FLOOR and the picture ends at BASE.
const SCALE = 50;                        // Pixels in a metre.
const DOOR = 430, PLATFORM = 1230, ARRIVAL = 4950, GATE = 6130, STEPS = 6540, TERRACE = 6840;
const RISE = 150;                        // Height of the top of the steps.
// When things happen, in seconds. The soundtrack uses the same times.
const OPENS = .5, LEAVES = 1, TRAIN_IN = 5.2, BOARDS = 5.8, DEPARTS = 6.4, ARRIVES = 11.2, ALIGHTS = 11.7;
const AT_GATE = 17.1, THROUGH = 17.9, AT_STEPS = 19.9, AT_TOP = 21.5, IN_PLACE = 22.1, SCORES = 24.4, WIPE = 29.2;
export const LENGTH = 30.4;
const PATH = [[0, DOOR], [LEAVES, DOOR], [5.3, PLATFORM], [ALIGHTS, PLATFORM], [AT_GATE, GATE - 26], [THROUGH - .3, GATE - 22],
  [THROUGH + .2, GATE + 44], [AT_STEPS, STEPS], [AT_TOP, TERRACE], [IN_PLACE, TERRACE + 82]];
const FACES = SKINS, TROUSERS = ['#2b3444', '#33476b', '#6d6657'];

function trainAt(t) {
  if (t < TRAIN_IN) return PLATFORM - 2300 * (1 - max(0, (t - 2.9) / (TRAIN_IN - 2.9))) ** 2.2;
  return PLATFORM + (ARRIVAL - PLATFORM) * smooth((t - DEPARTS) / (ARRIVES - DEPARTS));
}

function walk(t, keys = PATH) {
  for (let i = 0; i + 1 < keys.length; i++) {
    const [a, x] = keys[i], [b, y] = keys[i + 1];
    if (t < b) return x + (y - x) * max(0, (t - a) / (b - a));
  }
  return keys[keys.length - 1][1];
}

function fanAt(t) {
  if (t >= BOARDS && t < ALIGHTS) return trainAt(t);
  return t >= ALIGHTS ? walk(t, [[ALIGHTS, ARRIVAL], ...PATH.slice(4)]) : walk(t);
}

/** Height of the ground: flat, up the steps, then down the terrace. */
function floorAt(x) {
  if (x < STEPS) return 0;
  if (x < TERRACE) return RISE * (x - STEPS) / (TERRACE - STEPS);
  return max(20, RISE - Math.floor((x - TERRACE) / 40) * 17);
}

const cameraAt = t => [-.45, -.3, -.15, 0, .15, .3, .45].reduce((sum, d) => sum + fanAt(t + d), 0) / 7 - 480 + 190 * smooth((t - 20.2) / 2.6);

/** Stands in for the 3D stage, so that players can be drawn from the side. */
const side = {
  eye: [0, 0, 900], shade: '#151a20', cam: 0, floor: 0,
  project: (x, y, z) => [x * SCALE - side.cam, FLOOR + z * 9 - side.floor - y * SCALE],
  depth: (x, z) => 20 - z,
  zoom: () => SCALE,
};

/** A supporter in club colours, jeans and a scarf. */
class Fan extends Player {
  constructor([shirt, trim], where, acts, { z = 0, jeans = TROUSERS[1], rides = false, ...look }) {
    super([shirt, trim, jeans, jeans], [], acts, look);
    Object.assign(this, { where, z, rides, trousers: [blend(jeans, INK, .25), jeans], colours: [shirt, trim !== shirt ? trim : WHITE] });
  }

  at(t) { return [this.where(t) / SCALE, this.z]; }

  motion(t) {
    const x = (this.where(t + .04) - this.where(t - .04)) / .08 / SCALE;
    return [abs(x) < 7 ? x : 0, 0];
  }

  draw(c, t, dt, left, right) {
    const x = this.where(t);
    if (x - side.cam < left - 90 || x - side.cam > right + 90) return;
    // The floor of the train is a step up.
    side.floor = this.rides && t >= BOARDS && t < ALIGHTS ? 18 : floorAt(x);
    this.move(side, t, dt, [x / SCALE + 1, 1, this.z]);
    this.paint(c);
    const { flat } = this;
    let path;
    if (this.acts.some(([at]) => at <= t)) {
      // Held up between both hands.
      const [a, b] = flat.handl, [d, e] = flat.handr;
      path = [a - 17, b + 13, a - 12, b, d + 12, e, d + 17, e + 13];
    } else {
      const neck = [0, 1].map(k => { const m = (flat.shoulderl[k] + flat.shoulderr[k]) / 2; return m + (flat.head[k] - m) * .4; });
      const speed = this.motion(t)[0], wave = sin(t * 11 + this.z) * 3 * min(1, speed), [X, Y] = neck;
      path = [X + 7, Y + 1, X - 6, Y + 1, X - 13 - speed * 3, Y + 9 - speed + wave, X - 17 - speed * 6, Y + 20 - speed * 3 - wave];
    }
    line(c, path, this.colours[0], 9, 'butt');
    line(c, path, this.colours[1], 3, 'butt');
  }
}

/** Shapes that never change, drawn only while they are on the screen. */
class Layer {
  constructor(rate) { this.rate = rate; this.items = []; }
  add(x, X, draw) { this.items.push([x, X, draw]); }
  box(x, y, X, Y, colour) { this.add(x, X, c => box(c, x, y, X, Y, colour)); }
  oval(x, y, X, Y, colour) { this.add(x, X, c => oval(c, x, y, X, Y, colour)); }
  shape(colour, ...xy) { this.spread(xy, c => poly(c, xy, colour)); }
  hill(colour, ...xy) { this.spread(xy, c => blob(c, xy, colour)); }
  line(colour, width, ...xy) { this.spread(xy, c => line(c, xy, colour, width), width); }
  spread(xy, draw, pad = 0) {
    const xs = xy.filter((_, i) => i % 2 === 0);
    this.add(min(...xs) - pad, max(...xs) + pad, draw);
  }
  sign(x, y, words, size, back, colour = readable(back), pad = 12) {
    this.add(x - 200, x + 200, c => {
      const w = measure(c, words, size) / 2 + pad;
      box(c, x - w, y - size * .72, x + w, y + size * .72, back);
      text(c, words, x, y, size, colour, 'center');
    });
  }
  draw(c, cam, left, right) {
    const shift = cam * this.rate;
    c.save();
    c.translate(-shift, 0);
    for (const [x, X, draw] of this.items) if (X - shift > left && x - shift < right) draw(c);
    c.restore();
  }
}

export class Journey {
  constructor(canvas, { kits, scarves, onLap }) {
    Object.assign(this, { canvas, kits, scarves, onLap, c: canvas.getContext('2d') });
    this.rng = randomness(7);
    this.kit = kits[scarves[Math.floor(Math.random() * scarves.length)]];
    [this.shirt, this.trim] = this.kit;
    this.far = new Layer(.12);
    this.mid = new Layer(.38);
    this.near = new Layer(1);
    this.front = new Layer(1);
    this.scenery();
    this.passengers = range(16).map(i => [-520 + i * 52, this.rng.choice(FACES), this.rng.choice([this.shirt, this.shirt, this.trim, '#5d6b7a'])])
      .filter(([x]) => abs(x) >= 60 && this.rng.next() > .25);
    this.platforms();
    this.people();
    this.lap = -1;
    this.begin = this.last = performance.now();
    this.frame = this.frame.bind(this);
  }

  start() { this.handle = requestAnimationFrame(this.frame); }
  stop() { cancelAnimationFrame(this.handle); }
  get time() { return (performance.now() - this.begin) / 1000 % LENGTH; }

  frame(now) {
    const since = max(0, now - this.begin) / 1000, lap = Math.floor(since / LENGTH);
    if (lap !== this.lap) {
      this.lap = lap;
      this.onLap();
    }
    this.draw(since % LENGTH, clamp((now - this.last) / 1000, 0, .06));
    this.last = now;
    this.handle = requestAnimationFrame(this.frame);
  }

  // Scenery

  scenery() {
    const { rng, far, mid, near } = this;
    for (let i = -2; i < 9; i++) {
      const x = i * 260 - 120, k = (i + 6) % 6;
      far.hill(i % 2 ? '#4c6a83' : '#54748d', x - 60, FLOOR, x + 60, 300 + k % 3 * 22, x + 230, 285 + k % 2 * 30, x + 430, FLOOR);
    }
    // Rooftops behind both towns, with fields between.
    for (let x = -420; x < 3700;) {
      if (x > 520 && x < 1880) {
        mid.hill(rng.choice(['#4f8a55', '#5a9860', '#47804e']), x - 120, FLOOR, x + 20, 350 + rng.whole(0, 30), x + 190, 350 + rng.whole(0, 30), x + 330, FLOOR);
        x += 150;
        continue;
      }
      const w = rng.whole(60, 110), h = rng.whole(70, 130), colour = rng.choice(['#3d4a5e', '#445268', '#374457']);
      mid.box(x, FLOOR - h, x + w, FLOOR, colour);
      mid.shape(colour, x - 4, FLOOR - h, x + w / 2, FLOOR - h - 24, x + w + 4, FLOOR - h);
      for (let k = 0; k < 3; k++) mid.box(x + 12 + k * w / 4, FLOOR - h + 18, x + 20 + k * w / 4, FLOOR - h + 30, '#f4cf7a');
      x += w + 6;
    }
    // The ground looms behind the second town.
    mid.shape('#28323f', 2400, FLOOR, 2430, 250, 2470, 232, 3010, 232, 3050, 250, 3080, FLOOR);
    for (const x of [2420, 3060]) {
      mid.line('#3c4856', 7, x, FLOOR, x, 206);
      mid.box(x - 30, 186, x + 30, 214, '#eef4f8');
    }
    near.box(-900, FLOOR, 1010, BASE + 4, '#59626c');
    near.box(-900, FLOOR, 1010, FLOOR + 5, '#79838d');
    near.box(1010, FLOOR, 5180, BASE + 4, '#4d7a48');
    near.box(5180, FLOOR, 9000, BASE + 4, '#59626c');
    near.box(5180, FLOOR, 9000, FLOOR + 5, '#79838d');
    for (let x = 1650; x < 4700; x += 46) near.box(x, FLOOR + 3, x + 26, FLOOR + 8, '#6b5744');
    near.box(700, FLOOR - 3, 5300, FLOOR + 2, '#a9b2ba');
    for (let i = -3; i < 5; i++) this.house(-250 + i * 225, rng.choice(['#a4523d', '#b5644a', '#96503f']), i === 3);
    for (const x of [300, 760, 5702]) {
      near.line('#262d35', 5, x, FLOOR, x, 250, x + 22, 240);
      near.oval(x + 12, 234, x + 38, 250, '#ffe6a3');
    }
    this.countryside();
    this.town();
    this.stadium();
  }

  house(x, brick, home) {
    const { near, rng, shirt, trim } = this;
    near.box(x, 262, x + 221, FLOOR, brick);
    near.shape('#39424d', x - 6, 264, x + 22, 206, x + 200, 206, x + 228, 264);
    near.box(x + 158, 184, x + 184, 226, blend(brick, INK, .2));
    for (const [X, y] of [[x + 26, 286], [x + 140, 286], [x + 140, 356]]) {
      near.box(X, y, X + 54, y + 44, '#f1ede2');
      near.box(X + 4, y + 4, X + 50, y + 40, home || rng.next() < .5 ? '#f7cf74' : '#46586c');
      near.line('#f1ede2', 3, X + 27, y + 3, X + 27, y + 41);
    }
    if (home) {
      // A flag in the window leaves no doubt who lives here.
      near.box(x + 144, 290, x + 190, 326, shirt);
      near.box(x + 144, 303, x + 190, 313, trim);
      near.box(DOOR - 26, 346, DOOR + 26, FLOOR, '#f1ede2');
      near.box(DOOR - 21, 351, DOOR + 21, FLOOR, '#ffdf93');
    } else {
      near.box(x + 30, 346, x + 82, FLOOR, '#f1ede2');
      near.box(x + 35, 351, x + 77, FLOOR, rng.choice(['#2f5f57', '#31486e', '#6b3440']));
    }
  }

  countryside() {
    const { near, rng } = this;
    for (let i = 0; i < 26; i++) {
      const x = rng.whole(1750, 4650), h = rng.whole(60, 110);
      near.box(x - 4, FLOOR - h * .5, x + 4, FLOOR, '#5a4331');
      near.oval(x - h * .36, FLOOR - h - 14, x + h * .36, FLOOR - h * .3, rng.choice(['#3c7a45', '#346c3d', '#4a8a4d']));
    }
    for (const x of [2300, 2370, 2520, 3500, 3590, 3640]) {
      near.oval(x, FLOOR - 32, x + 36, FLOOR - 10, '#f2f1ea');
      near.oval(x + 28, FLOOR - 34, x + 44, FLOOR - 20, '#2b2b2b');
      for (const k of [8, 26]) near.line('#2b2b2b', 3, x + k, FLOOR - 12, x + k, FLOOR - 2);
    }
  }

  platforms() {
    const { front } = this;
    for (const [x, name] of [[PLATFORM - 190, 'HOME'], [ARRIVAL - 190, 'AWAY']]) {
      front.box(x - 30, FLOOR, x + 430, BASE + 4, '#8b949c');
      front.box(x - 30, FLOOR + 5, x + 430, FLOOR + 9, '#f2c53d');
      for (const X of [x, x + 400]) front.box(X - 4, 232, X + 4, FLOOR, '#2c5a52');
      front.shape('#2c5a52', x - 40, 236, x - 20, 214, x + 420, 214, x + 440, 236);
      for (let i = 0; i < 24; i++) front.shape('#e8efe9', x - 40 + i * 20, 236, x - 20 + i * 20, 236, x - 30 + i * 20, 248);
      front.sign(x + 300, 268, name, 19, '#1d2f57', WHITE);
    }
  }

  town() {
    const { near } = this;
    near.box(5400, 250, 5690, FLOOR, '#3c5a4c');
    near.shape('#2b333c', 5392, 252, 5414, 206, 5676, 206, 5698, 252);
    near.sign(5545, 276, 'THE OFFSIDE ARMS', 21, '#1c2a24', '#f3cf6d');
    for (const x of [5420, 5510, 5610]) {
      near.box(x, 306, x + 62, 372, '#f8d98d');
      near.line('#2b4338', 4, x + 31, 306, x + 31, 372);
    }
    near.box(5420, 382, 5480, FLOOR, '#26392f');
    near.box(5712, 276, 5872, FLOOR, '#a9b8c4');
    near.shape('#2b333c', 5706, 278, 5726, 240, 5858, 240, 5878, 278);
    near.sign(5792, 300, 'CHIPPY', 20, '#1f6fa8', WHITE);
    near.box(5732, 326, 5852, 392, '#fbe7a9');
    // The burger van.
    near.box(5890, 322, 6050, 412, '#f4efe4');
    near.box(5908, 342, 6000, 378, '#3a2c26');
    for (let i = 0; i < 6; i++) near.box(5902 + i * 18, 334, 5920 + i * 18, 350, i % 2 ? '#e04848' : WHITE);
    near.sign(5970, 396, 'BURGERS', 14, '#e04848', WHITE, 6);
    for (const x of [5922, 6020]) near.oval(x - 15, FLOOR - 32, x + 15, FLOOR - 2, '#20262d');
  }

  /** A slice through the away end, with the pitch beyond it. */
  stadium() {
    const { near, rng, shirt, trim } = this;
    near.box(7190, 222, 8700, FLOOR, '#222a32');
    near.box(7180, 204, 8700, 226, '#171c21');
    const colours = ['#d8dee5', blend('#d8dee5', INK, .3), '#8792a0', '#5b6674'];
    // Everyone in one colour is a single shape, which phones draw much faster.
    const seats = range(360).map(i => [7200 + i % 60 * 19 + (i / 60 & 1) * 9, 244 + Math.floor(i / 60) * 24, rng.choice(colours)]);
    for (const colour of colours) {
      const heads = new Path2D();
      for (const [x, y, own] of seats) if (own === colour) {
        heads.moveTo(x + 6, y);
        heads.arc(x, y, 6, 0, 2 * PI);
      }
      near.add(7190, 8400, c => { c.fillStyle = colour; c.fill(heads); });
    }
    for (const x of [7270, 7960]) {
      near.line('#55616e', 8, x, 210, x, 150);
      near.box(x - 50, 112, x + 50, 154, '#e8f0f6');
      for (let i = 0; i < 8; i++) near.oval(x - 46 + i % 4 * 24, 115 + (i >> 2) * 19, x - 28 + i % 4 * 24, 132 + (i >> 2) * 19, '#fffbe0');
    }
    near.box(7100, FLOOR - 42, 8700, BASE + 4, '#2f9e55');
    for (let x = 7200; x < 8700; x += 180) near.box(x, FLOOR - 42, x + 90, BASE + 4, '#2a9150');
    near.box(7110, FLOOR - 68, 8700, FLOOR - 40, shirt);
    near.box(7110, FLOOR - 68, 8700, FLOOR - 62, trim);
    // Concrete, with the concourse cut out of it.
    near.shape('#39434e', GATE - 60, FLOOR, GATE - 60, 236, TERRACE - 60, 236, TERRACE, FLOOR - RISE, TERRACE, FLOOR);
    near.box(GATE + 40, 300, STEPS, FLOOR, '#1f262e');
    near.shape('#1f262e', STEPS, 300, TERRACE - 140, 236, TERRACE - 40, 236, TERRACE, FLOOR - RISE, STEPS, FLOOR);
    for (let i = 0; i < 14; i++) for (let k = 0; k < 3; k++) {
      const x = GATE - 58 + k * 34 - i % 2 * 8;
      near.box(x, 240 + i * 14, x + 30, 251 + i * 14, (i + k) % 3 ? '#9c4f3c' : '#8a4535');
    }
    near.box(GATE - 28, 330, GATE + 42, FLOOR, '#1f262e');
    near.sign(GATE + 6, 216, 'AWAY SUPPORTERS', 24, shirt, readable(shirt), 16);
    near.sign(6345, 326, 'PIES', 22, '#f3cf6d', INK);
    near.box(6290, 350, 6400, FLOOR, '#4a5663');
    near.box(6290, 350, 6400, 358, '#c9d2da');
    for (let i = 0; i < 4; i++) near.oval(6300 + i * 25, 340, 6320 + i * 25, 352, '#d79a4e');
    for (const x of [6250, 6450]) near.box(x - 20, 302, x + 20, 307, '#fff3c4');
    for (let i = 0; i < 15; i++) near.box(STEPS + i * 20, FLOOR - (i + 1) * 10, TERRACE, FLOOR - i * 10 + 1, blend('#5a6672', '#7b8793', i / 15));
    for (let i = 0; i < 8; i++) near.box(TERRACE + i * 40, FLOOR - RISE + i * 17, TERRACE + (i + 1) * 40, BASE + 4, i % 2 ? '#4a5560' : '#525e6a');
    near.line(WHITE, 6, 7440, FLOOR - 14, 7440, FLOOR - 122);
  }

  people() {
    const { rng, kit } = this;
    this.hero = new Fan(kit, fanAt, [[SCORES + .15, 'cheer']], { rides: true });
    this.others = [[5060, 196], [5190, 186], [5420, 170], [5600, 160], [5700, 150]].map(([x, pace], i) => {
      const keys = [[11.6, x], [11.6 + (GATE - 70 - x) / pace, GATE - 70]];
      return new Fan(kit, t => t < 16.6 ? walk(t, keys) : GATE - 70 + (t - 16.6) * 420, [],
        { z: 1 + i % 2 * .8, skin: i % 4, hair: (i + 1) % 4, jeans: rng.choice(TROUSERS) });
    });
    // Regulars who are already in their places.
    [24, 140, 196, 262].forEach((x, i) => this.others.push(new Fan(kit, () => TERRACE + x, [[SCORES + .05 * i, 'cheer']],
      { z: .6 * (i % 2), skin: (i + 1) % 4, hair: i % 4, jeans: rng.choice(TROUSERS) })));
    this.others.sort((a, b) => a.z - b.z);
    this.crowd = range(8).map(i => [8, 27].map(k => [TERRACE + k + i * 40, FLOOR - RISE + i * 17 - 8, rng.choice([this.shirt, this.shirt, this.trim]), rng.choice(FACES)]));
    this.smoke = range(16).map(() => [blend(this.shirt, '#93a0ad', .15 + .35 * rng.next()), TERRACE + rng.choice([230, 310]), rng.uniform(0, 1.6), rng.uniform(-26, 26)]);
    this.bits = range(44).map(() => [rng.choice([this.shirt, this.trim, '#ffd23f']), TERRACE + rng.uniform(0, 320), rng.uniform(-60, 60), rng.uniform(120, 230)]);
  }

  // One frame

  draw(t, dt) {
    const { c } = this, [w, h, dpr] = fit(this.canvas);
    if (!w || !h) return;
    // Show at least 620 across, so that a phone sees both the fan and the goal, and at most 1200.
    const scale = max(min(h / BASE, w / 620), w / 1200), wide = w / scale, spare = 960 - wide;
    const left = spare > 0 ? spare * (.5 + .1 * smooth((t - 20.2) / 2.6)) : spare / 2, right = left + wide, top = BASE - h / scale;
    const cam = side.cam = cameraAt(t);
    c.setTransform(dpr * scale, 0, 0, dpr * scale, -left * dpr * scale, -top * dpr * scale);
    this.sky(t, left, right, top);
    this.far.draw(c, cam, left, right);
    this.mid.draw(c, cam, left, right);
    this.near.draw(c, cam, left, right);
    c.save();
    c.translate(-cam, 0);
    const open = smooth((t - OPENS) / .35) * (1 - smooth((t - 1.7) / .4));
    box(c, DOOR - 21, 351, DOOR + 21 - 38 * open, FLOOR, this.shirt);
    this.net(t);
    c.translate(trainAt(t), 0);
    const riding = t >= BOARDS && t < ALIGHTS, passing = abs(trainAt(t) - cam - 480) < 1500;
    if (passing) this.trainBack();
    c.restore();
    if (riding) this.hero.draw(c, t, dt, left, right);
    c.save();
    c.translate(trainAt(t) - cam, 0);
    if (passing) this.trainFront(t);
    c.restore();
    this.front.draw(c, cam, left, right);
    c.save();
    c.translate(-cam, 0);
    this.turnstile(t);
    this.crowd.forEach((row, i) => {
      const hop = -abs(sin(t * (6 + 3 * smooth((t - SCORES) / .2)) + i * 1.7)) * (4 + 17 * smooth((t - SCORES) / .2));
      for (const [x, y, shirt, skin] of row) {
        box(c, x - 9, y - 34 + hop, x + 9, y + 6 + hop, shirt);
        oval(c, x - 7, y - 49 + hop, x + 7, y - 34 + hop, skin);
      }
    });
    c.restore();
    for (const p of this.others) if (p.z <= 0) p.draw(c, t, dt, left, right);
    if (!riding && t > OPENS + .1) this.hero.draw(c, t, dt, left, right);
    for (const p of this.others) if (p.z > 0) p.draw(c, t, dt, left, right);
    c.save();
    c.translate(-cam, 0);
    this.goal(t);
    c.restore();
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.title(w, h, scale);
    c.setTransform(dpr * scale, 0, 0, dpr * scale, -left * dpr * scale, -top * dpr * scale);
    this.wipe(t, left, right, top);
  }

  title(w, h, scale) {
    const { c } = this, margin = max(20, (w - 1000) / 2 + 24), size = min(w * .145, 76 * scale, h * .165, 104);
    text(c, 'Away Days', margin - size * .04, size * .95, size, WHITE);
    text(c, 'The more obscure your answer, the better the goal.', margin, size * 1.75, clamp(size * .2, 15, 22), WHITE, 'left', w - margin * 2);
  }

  /** Dawn, day, dusk and night, in time with the trip. */
  sky(t, left, right, top) {
    const { c } = this, looks = [[0, '#2b3a78', '#e39a6c'], [6, '#1f5c9e', '#8fc0e2'], [11, '#2060a2', '#93bfdd'], [16, '#332d63', '#df7a5f'],
      [20, '#10162e', '#34386f'], [99, '#0d1226', '#2a3161']];
    const i = looks.findIndex((look, k) => t < looks[k + 1][0]), a = looks[i], b = looks[i + 1], s = (t - a[0]) / (b[0] - a[0]);
    const high = blend(a[1], b[1], s), low = blend(a[2], b[2], s), step = (BASE - top) / 12;
    for (let k = 0; k < 12; k++) box(c, left, top + k * step, right, top + (k + 1) * step + 1, blend(high, low, k / 11));
    const x = 700 + t * 6, y = 330 - 1100 * (t / 17) * (1 - t / 17);
    if (t < 17) oval(c, x - 30, y - 30, x + 30, y + 30, '#ffe9b0');
  }

  trainBack() {
    const { c } = this;
    box(c, -560, 250, 330, 414, '#2a3139');
    for (const [x, skin, shirt] of this.passengers) {
      oval(c, x - 11, 300, x + 11, 324, skin);
      box(c, x - 15, 324, x + 15, 360, shirt);
    }
  }

  trainFront(t) {
    const { c, shirt: stripe } = this, body = '#e9edf0';
    box(c, -560, 238, 330, 286, body);
    for (const [a, b] of [[-560, -36], [36, 330]]) {
      box(c, a, 346, b, 412, body);
      box(c, a, 362, b, 378, stripe);
    }
    for (const x of [-560, -456, -352, -248, -144, -46, 36, 134, 232]) box(c, x, 280, x + 10, 350, body);
    poly(c, [322, 238, 372, 262, 418, 346, 430, 412, 322, 412], body);
    poly(c, [338, 262, 364, 270, 398, 338, 338, 338], '#27323d');
    poly(c, [322, 362, 422, 362, 426, 378, 322, 378], stripe);
    box(c, -560, 410, 424, 418, '#20262d');
    for (const x of [-480, -400, -160, 120, 200, 340]) oval(c, x - 13, 408, x + 13, 434, '#20262d');
    const gap = 31 * (smooth((t - TRAIN_IN) / .3) - smooth((t - BOARDS - .15) / .35) + smooth((t - ARRIVES) / .3));
    for (const s of [-1, 1]) {
      const x = s < 0 ? -36 - gap : gap;
      box(c, x, 284, x + 36, 412, blend(body, INK, .12));
      box(c, x + 6, 292, x + 30, 342, '#5d7488');
    }
  }

  turnstile(t) {
    const { c } = this, turn = 2 * PI / 3 * smooth((t - THROUGH + .35) / .5);
    box(c, GATE - 14, FLOOR - 46, GATE + 14, FLOOR, '#c33b3b');
    box(c, GATE - 14, FLOOR - 52, GATE + 14, FLOOR - 44, '#e9eef2');
    for (let i = 0; i < 3; i++) {
      const a = -PI / 2 + turn + i * 2 * PI / 3;
      line(c, [GATE, FLOOR - 50, GATE + 38 * cos(a), FLOOR - 50 + 22 * sin(a)], '#dfe6ec', 6);
    }
  }

  /** The goal, seen from the side, right in front of the away end. */
  net(t) {
    const push = t > SCORES ? 26 * max(0, 1 - (t - SCORES) / .9) * cos(min(.9, t - SCORES) * 9) : 0;
    const back = 7376, front = 7440, top = FLOOR - 120, low = FLOOR - 14, path = [];
    for (let i = 0; i < 7; i++) {
      const f = i / 6, y = top + (low - top) * f, x = back - push * sin(PI * f) + 14 * (1 - f);
      path.push(...(i % 2 ? [x, y, front, y] : [front, y, x, y]));
    }
    for (let i = 1; i < 6; i++) {
      const x = front + (back - front) * i / 6;
      path.push(x, i % 2 ? low : top, x, i % 2 ? top : low);
    }
    line(this.c, path, '#dbe6df', 1, 'butt');
  }

  goal(t) {
    const { c } = this, s = (t - SCORES + .75) / .75, since = t - SCORES;
    let x = 7990, y = FLOOR - 24;
    if (s >= 1) {
      const drop = min(1, (s - 1) * 1.6);
      [x, y] = [7394 + 8 * drop, FLOOR - 74 + 52 * drop * drop];
    } else if (s >= 0) [x, y] = [7990 + (7394 - 7990) * s, FLOOR - 24 - 50 * s - 190 * s * (1 - s)];
    if (t > AT_STEPS) {
      oval(c, x - 11, y - 11, x + 11, y + 11, INK);
      oval(c, x - 9, y - 9, x + 9, y + 9, WHITE);
    }
    for (const [colour, X, start, sway] of this.smoke) {
      const age = since - start - .2, life = age % 1.9, r = 8 + 22 * life;
      if (age < 0) continue;
      const px = X + sway * life + 10 * sin(life * 4), py = FLOOR - floorAt(X) - 118 - 28 * life;
      oval(c, px - r, py - r * .8, px + r, py + r * .8, colour);
    }
    if (since > 0 && since < 3.2) for (const [colour, X, vx, vy] of this.bits) {
      const px = X + vx * since, py = FLOOR - floorAt(X) - 80 - vy * since + 150 * since * since;
      if (py < BASE - 6) box(c, px - 4, py - 3, px + 4, py + 3, colour);
    }
  }

  /** Bars in club colours cross the screen to hide the return to the front door. */
  wipe(t, left, right, top) {
    // The second half of the wipe happens at the start of the next lap.
    const s = t >= WIPE ? (t - WIPE) / (LENGTH - WIPE) : t < .7 ? 1 + t / .7 : 0;
    if (s <= 0 || s >= 2) return;
    const lean = 90 * (BASE - top) / 462, count = Math.ceil((right - left + lean) / 98) + 2, all = count * 98;
    const edge = s < 1 ? left - lean + (1 - s) * (right - left + lean) : left - lean - (s - 1) * (all + lean);
    for (let i = 0; i < count; i++) {
      const x = edge + i * 98, kit = this.kits[this.scarves[i % this.scarves.length]];
      for (const [a, b, colour] of [[0, 99, kit[0]], [38, 58, kit[1]]])
        poly(this.c, [x + a + lean, top, x + b + lean, top, x + b, BASE, x + a, BASE], colour);
    }
  }
}
