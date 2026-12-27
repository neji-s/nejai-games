// A small 3D stadium: camera, pitch, crowd, players and ball. Matches awaydays/stage.py.
//
// Distances are in metres. x runs across the pitch with 0 in the middle of the goal, y is height,
// and z is the distance from the goal line, so everyone attacks towards z = 0.
import { INK, WHITE, SKINS, PI, sin, cos, abs, min, max, hypot, atan2, range, blend, poly, line, oval, text, box } from './draw.js';

export const W = 960, H = 640;
const FOCUS = 820, NEAR = .8;
const SIZE = 1.16;           // Players are drawn slightly large so they read clearly.
const HAIRS = ['#2b1d14', '#15100d', '#6b4423', '#c79a4b'];

/** Follow a smooth path through keys of [time, value, value...]. */
export function between(keys, t) {
  const last = keys.length - 1;
  if (t <= keys[0][0]) return keys[0].slice(1);
  if (t >= keys[last][0]) return keys[last].slice(1);
  let i = 0;
  while (t >= keys[i + 1][0]) i++;
  const a = keys[i], b = keys[i + 1], before = keys[max(0, i - 1)], after = keys[min(last, i + 2)];
  const gap = b[0] - a[0], s = (t - a[0]) / gap, s2 = s * s, s3 = s2 * s, out = [];
  for (let k = 1; k < a.length; k++) {
    // The speed at each key comes from its neighbours. The path starts and ends at rest.
    const go = i ? (b[k] - before[k]) / (b[0] - before[0]) : 0;
    const stop = i + 2 <= last ? (after[k] - a[k]) / (after[0] - a[0]) : 0;
    out.push((2 * s3 - 3 * s2 + 1) * a[k] + (s3 - 2 * s2 + s) * gap * go + (3 * s2 - 2 * s3) * b[k] + (s3 - s2) * gap * stop);
  }
  return out;
}

// A pose is a set of joint angles in radians. Anything left out is 0.
const JOINTS = ['lean', 'hip_l', 'knee_l', 'hip_r', 'knee_r', 'arm_l', 'out_l', 'elbow_l', 'arm_r', 'out_r', 'elbow_r', 'pitch', 'roll'];
const pose = angles => JOINTS.map(j => angles[j] || 0);
const mix = (a, b, amount) => a.map((x, i) => x + (b[i] - x) * amount);

/** One moment of a run. Effort goes from 0 for standing to 1 for sprinting. */
function running(phase, e) {
  const s = sin(phase), c = cos(phase);
  return pose({
    lean: .08 + .2 * e,
    hip_l: (.16 + .82 * s) * e, knee_l: .12 + (.3 + 1.15 * max(0, c)) * e,
    hip_r: (.16 - .82 * s) * e, knee_r: .12 + (.3 + 1.15 * max(0, -c)) * e,
    arm_l: -.95 * s * e, out_l: .22, elbow_l: .3 + 1.2 * e,
    arm_r: .95 * s * e, out_r: .22, elbow_r: .3 + 1.2 * e,
  });
}

const WIND = pose({ lean: .05, hip_l: .25, knee_l: .35, hip_r: -.95, knee_r: 1.5, arm_l: .5, out_l: 1.25, elbow_l: .3, arm_r: -.7, out_r: .5, elbow_r: .4 });
const STRIKE = pose({ lean: .32, hip_l: -.1, knee_l: .2, hip_r: .4, knee_r: .12, arm_l: .2, out_l: 1.2, elbow_l: .3, arm_r: -.4, out_r: .7, elbow_r: .4 });
const FOLLOW = pose({ lean: .02, hip_l: -.25, knee_l: .15, hip_r: 1.35, knee_r: .15, arm_l: .9, out_l: .7, elbow_l: .3, arm_r: -.8, out_r: .6, elbow_r: .3 });
const TAP = pose({ lean: .1, hip_l: -.15, knee_l: .25, hip_r: .7, knee_r: .1, arm_l: .3, out_l: .9, elbow_l: .4, arm_r: -.4, out_r: .6, elbow_r: .4 });
const SLIDE = pose({ hip_l: .35, knee_l: 1.7, hip_r: .3, knee_r: .05, arm_l: -.7, out_l: .8, arm_r: -.5, out_r: 1.2, pitch: 1.2 });
const CHEER = pose({ lean: -.12, arm_l: 2.6, out_l: .5, elbow_l: .2, arm_r: 2.6, out_r: .5, elbow_r: .2 });
const SLUMP = pose({ lean: .22, knee_l: .15, knee_r: .15, arm_l: 2.2, out_l: .55, elbow_l: 2.1, arm_r: 2.2, out_r: .55, elbow_r: 2.1 });
const DUCK = pose({ lean: .95, hip_l: 1.5, knee_l: 2.3, hip_r: 1.2, knee_r: 2.2, arm_l: 2.1, out_l: .4, elbow_l: 2, arm_r: 2.1, out_r: .4, elbow_r: 2 });
const READY = pose({ lean: .3, hip_l: .55, knee_l: .9, hip_r: .55, knee_r: .9, arm_l: .5, out_l: .8, elbow_l: .6, arm_r: .5, out_r: .8, elbow_r: .6 });
const LOOK = pose({ lean: -.22, knee_l: .1, knee_r: .1, arm_l: .3, out_l: .5, elbow_l: .2, arm_r: 2.2, out_r: .3, elbow_r: 1.9 });
const NOD = pose({ lean: .5, hip_l: -.4, knee_l: .9, hip_r: -.3, knee_r: 1, arm_l: -.6, out_l: .9, elbow_l: .7, arm_r: -.6, out_r: .9, elbow_r: .7 });
const STILL = { slump: SLUMP, duck: DUCK, ready: READY, look: LOOK };

const dive = side => pose({
  lean: -.05, hip_l: side > 0 ? .5 : -.2, knee_l: side > 0 ? .9 : .2, hip_r: side > 0 ? -.2 : .5, knee_r: side > 0 ? .2 : .9,
  arm_l: 2.8, out_l: .15, arm_r: 2.8, out_r: .15, roll: 1.35 * side,
});

/** Move through [time, pose] steps and stay in the last one. */
function after(t, ...steps) {
  for (let i = 0; i + 1 < steps.length; i++) {
    const [a, first] = steps[i], [b, second] = steps[i + 1];
    if (t < b) {
      const s = max(0, (t - a) / (b - a));
      return mix(first, second, s * s * (3 - 2 * s));
    }
  }
  return steps[steps.length - 1][1];
}

/** The pose and height of an action, t seconds after it began. */
function act(name, t, base) {
  const arc = (length, height) => t > 0 && t < length ? height * 4 * (t / length) * (1 - t / length) : 0;
  switch (name) {
    case 'kick': case 'tap': {
      // The boot meets the ball .2 seconds in.
      const end = name === 'kick' ? FOLLOW : TAP;
      return [after(t, [0, base], [.11, name === 'kick' ? WIND : mix(base, WIND, .5)], [.2, STRIKE], [.32, end], [.42, end], [.62, base]), 0];
    }
    case 'slide': return [after(t, [0, base], [.18, SLIDE]), 0];
    case 'left': case 'right': return [after(t, [0, base], [.12, READY], [.32, dive(name === 'right' ? 1 : -1)]), arc(.75, .75)];
    case 'head': return [after(t, [0, base], [.15, mix(base, LOOK, .4)], [.3, NOD], [.5, base]), arc(.55, .75)];
    case 'overhead': {
      // Contact is .5 seconds in, upside down.
      const up = pose({ lean: .2, hip_l: 1.5, knee_l: .7, hip_r: .1, knee_r: 1.2, out_l: 1.2, out_r: 1.2, pitch: 1.3 });
      const hit = pose({ lean: .35, hip_l: .3, knee_l: .6, hip_r: 1.65, knee_r: .05, out_l: 1.4, out_r: 1.4, pitch: 1.95 });
      const flat = pose({ hip_l: .9, knee_l: .9, hip_r: 1.2, knee_r: .5, out_l: 1.3, out_r: 1.3, pitch: 1.6 });
      return [after(t, [0, base], [.14, READY], [.34, up], [.5, hit], [.85, flat]), arc(.9, 1.15)];
    }
    case 'cheer': return [after(t, [0, base], [.2, [...base.slice(0, 5), ...CHEER.slice(5)]]), abs(sin(t * 7)) * .28];
    case 'blown': return [after(t, [0, base], [.25, pose({ hip_l: 1.1, knee_l: .3, hip_r: 1.4, knee_r: .4, arm_l: 1.5, out_l: .6, arm_r: 1.7, out_r: .6, pitch: 1.2 })]), arc(.6, .8)];
    default: return [after(t, [0, base], [.25, STILL[name]]), 0];
  }
}

const middle = (a, b, amount) => [a[0] + (b[0] - a[0]) * amount, a[1] + (b[1] - a[1]) * amount];

/** Someone on the pitch. path is [time, x, z] keys and acts is [time, action] pairs. */
export class Player {
  constructor(kit, path, acts = [], { number = '', skin = 0, hair = 0, mop = false } = {}) {
    Object.assign(this, { kit, path, acts, number, mop, skin: SKINS[skin], hair: HAIRS[hair], heading: null, phase: 0, flat: null });
    const far = colour => blend(colour, INK, .16);
    const [shirt, trim, shorts, socks] = kit;
    // The far arm and leg are darker.
    this.tones = [[far(this.skin), far(socks), far(shorts), far(trim)], [this.skin, socks, shorts, trim]];
    this.ink = trim !== shirt ? trim : WHITE;
  }

  at(t) { return between(this.path, t); }

  motion(t) {
    const [x, z] = this.at(t - .04), [X, Z] = this.at(t + .04);
    return [(X - x) / .08, (Z - z) / .08];
  }

  move(stage, t, dt, ball) {
    const [x, z] = this.at(t), [vx, vz] = this.motion(t), speed = hypot(vx, vz);
    let current = null;
    for (const a of this.acts) if (t >= a[0]) current = a;
    if (current && current[1] === 'run') current = null;
    const fixed = current && ['left', 'right', 'overhead', 'blown'].includes(current[1]);
    const want = speed > 1.2 ? atan2(vx, -vz) : atan2(ball[0] - x, -(ball[2] - z));
    if (this.heading === null) this.heading = want;
    else if (!fixed) {
      const turn = ((want - this.heading + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;
      this.heading += max(-13 * dt, min(13 * dt, turn));
    }
    this.phase += speed * dt * 2.05 / (.55 + .075 * speed) * .62;
    let body = running(this.phase, min(1, speed / 6.5)), lift = 0;
    if (current) [body, lift] = act(current[1], t - current[0], body);
    this.place(stage, x, z, body, lift);
  }

  /** Work out where every joint is on the screen. */
  place(stage, x, z, body, lift) {
    const a = Object.fromEntries(JOINTS.map((j, i) => [j, body[i]]));
    // Joints as [forward, right, up] from the hips.
    const joints = {}, lean = [sin(a.lean), cos(a.lean)];
    for (const [side, sign] of [['l', -1], ['r', 1]]) {
      const h = a['hip_' + side], s = h - a['knee_' + side];
      const knee = [.44 * sin(h), .12 * sign, -.44 * cos(h)];
      const foot = [knee[0] + .45 * sin(s), .12 * sign, knee[2] - .45 * cos(s)];
      const shoulder = [.53 * lean[0], .21 * sign, .53 * lean[1]];
      const out = a['out_' + side], arm = a['arm_' + side], bend = arm + a['elbow_' + side];
      const elbow = [shoulder[0] + .29 * sin(arm) * cos(out), shoulder[1] + .29 * sin(out) * sign, shoulder[2] - .29 * cos(arm) * cos(out)];
      joints['hip' + side] = [0, .1 * sign, 0];
      joints['knee' + side] = knee;
      joints['foot' + side] = foot;
      joints['toe' + side] = [foot[0] + .2 * cos(s * .7), .14 * sign, foot[2] + .2 * sin(s * .7) - .02];
      joints['shoulder' + side] = shoulder;
      joints['elbow' + side] = elbow;
      joints['hand' + side] = [elbow[0] + .27 * sin(bend) * cos(out * .6), elbow[1] + .27 * sin(out * .6) * sign, elbow[2] - .27 * cos(bend) * cos(out * .6)];
      joints['sleeve' + side] = shoulder.map((p, i) => p + (elbow[i] - p) * .62);
    }
    joints.head = [.78 * lean[0] + .03, 0, .78 * lean[1]];
    joints.hair = [.76 * lean[0] - .03, 0, .83 * lean[1]];
    joints.chest = [.3 * lean[0] - .1, 0, .3 * lean[1]];
    const cp = cos(a.pitch), sp = sin(a.pitch), cr = cos(a.roll), sr = sin(a.roll), ch = cos(this.heading), sh = sin(this.heading);
    let low = Infinity;
    for (const key in joints) {
      let [f, r, u] = joints[key];
      [f, u] = [f * cp - u * sp, u * cp + f * sp];
      [r, u] = [r * cr + u * sr, u * cr - r * sr];
      joints[key] = [f, r, u];
      low = min(low, u);
    }
    // Stand the lowest joint on the grass, whatever the pose.
    const ground = lift + .06 - low, flat = {};
    for (const key in joints) {
      const [f, r, u] = joints[key];
      flat[key] = stage.project(x + (f * sh + r * ch) * SIZE, (u + ground) * SIZE, z + (r * sh - f * ch) * SIZE);
    }
    this.flat = flat;
    this.depth = stage.depth(x, z);
    this.hidden = this.depth < NEAR + .6;
    if (this.hidden) return;
    this.k = stage.zoom(this.depth) * SIZE;
    const spread = .34 + .1 * lift;
    this.shadow = range(10).flatMap(i => stage.project(x + spread * 1.35 * cos(i * PI / 5) + .12, .01, z + spread * sin(i * PI / 5)));
    this.shade = stage.shade;
    // The far arm and leg go behind the body.
    const side = sign => stage.depth(x + .3 * sign * ch, z + .3 * sign * sh);
    this.order = side(-1) > side(1) ? ['l', 'r'] : ['r', 'l'];
    this.behind = sh * (x - stage.eye[0]) - ch * (z - stage.eye[2]) > 0;
    this.upright = abs(a.pitch) + abs(a.roll) < .5;
  }

  paint(c) {
    if (this.hidden || !this.flat) return;
    const { flat, k } = this, w = size => max(1, size * k);
    const limb = (colour, width, ...points) => line(c, points.flat(), colour, w(width));
    const arm = layer => {
      const s = this.order[layer], [skin, , , trim] = this.tones[layer];
      limb(skin, .1, flat['shoulder' + s], flat['elbow' + s], flat['hand' + s]);
      limb(trim, .15, flat['shoulder' + s], flat['sleeve' + s]);
    };
    const leg = layer => {
      const s = this.order[layer], [skin, sock] = this.tones[layer];
      const hip = flat['hip' + s], knee = flat['knee' + s], foot = flat['foot' + s];
      limb(this.trousers ? this.trousers[layer] : skin, .145, hip, knee, foot);
      limb(sock, .15, middle(knee, foot, .25), foot);
      limb(this.trousers ? '#e8edf2' : INK, .12, foot, flat['toe' + s]);
    };
    const shorts = layer => {
      const s = this.order[layer];
      limb(this.tones[layer][2], .235, flat['hip' + s], middle(flat['hip' + s], flat['knee' + s], .62));
    };
    const patch = (points, colour, width) => { poly(c, points.flat(), colour); line(c, [...points, points[0]].flat(), colour, w(width)); };
    const round = (key, size, colour) => {
      const [x, y] = flat[key], r = size * k;
      oval(c, x - r, y - r, x + r, y + r, colour);
    };
    poly(c, this.shadow, this.shade);
    arm(0);
    leg(0);
    shorts(0);
    leg(1);
    shorts(1);
    patch([flat.hipl, flat.hipr], this.kit[2], .2);
    patch([flat.shoulderl, flat.shoulderr, flat.hipr, flat.hipl], this.kit[0], .17);
    // The number shows only when the player's back is towards the camera.
    if (this.number && this.behind && this.upright && .3 * k > 7) text(c, this.number, ...flat.chest, .4 * k, this.ink, 'center');
    const head = () => round('head', .15, this.skin), hair = () => round('hair', this.mop ? .2 : .148, this.hair);
    this.behind ? (head(), hair()) : (hair(), head());
    arm(1);
  }
}

/** The camera and everything that never moves. */
export class Stage {
  constructor(rng, colours, sky = ['#4c86c9', '#a9d2ee'], grass = ['#2f9e55', '#2a9150']) {
    this.rng = rng;
    this.shade = blend(grass[1], INK, .38);
    this.hit = null;
    this.sky = range(8).map(i => blend(sky[0], sky[1], i / 7));
    this.things = [];
    const shape = (colour, ...corners) => this.things.push({ colour, corners });
    // Stands: one behind the goal and one along each side.
    shape('#222a32', [-90, 0, -9], [90, 0, -9], [90, 15, -32], [-90, 15, -32]);
    shape('#171c21', [-90, 15, -32], [90, 15, -32], [90, 19, -32], [-90, 19, -32]);
    for (const s of [-1, 1]) {
      shape('#222a32', [s * 42, 0, -9], [s * 42, 0, 120], [s * 66, 15, 120], [s * 66, 15, -9]);
      shape('#171c21', [s * 66, 15, -32], [s * 66, 15, 120], [s * 66, 19, 120], [s * 66, 19, -32]);
    }
    for (let i = 0; i < 6; i++) this.crowd(colours, [-62, 1.6 + i * 2.4, -11 - i * 3.6], [62, 1.6 + i * 2.4, -11 - i * 3.6], 66);
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++)
      this.crowd(colours, [s * (44 + i * 5.4), 1.6 + i * 3.4, -6], [s * (44 + i * 5.4), 1.6 + i * 3.4, 96], 42);
    shape(grass[1], [-42, 0, -9], [42, 0, -9], [42, 0, 125], [-42, 0, 125]);
    for (let i = 0; i < 10; i++) shape(grass[0], [-42, 0, i * 11], [42, 0, i * 11], [42, 0, i * 11 + 5.5], [-42, 0, i * 11 + 5.5]);
    for (let i = 0; i < 10; i++)
      shape(colours[i % colours.length], [-40 + i * 8, 0, -8], [-32.4 + i * 8, 0, -8], [-32.4 + i * 8, 1, -8], [-40 + i * 8, 1, -8]);
    for (const [x, z, X, Z] of [[-34, 0, 34, 0], [-34, 52.5, 34, 52.5], [-34, 0, -34, 105], [34, 0, 34, 105], [-20.2, 0, -20.2, 16.5], [20.2, 0, 20.2, 16.5],
      [-20.2, 16.5, 20.2, 16.5], [-9.2, 0, -9.2, 5.5], [9.2, 0, 9.2, 5.5], [-9.2, 5.5, 9.2, 5.5]]) {
      const w = .07;
      if (x === X) shape('#dff0e4', [x - w, 0, z], [x + w, 0, z], [x + w, 0, Z], [x - w, 0, Z]);
      else shape('#dff0e4', [x, 0, z - w], [X, 0, z - w], [X, 0, z + w], [x, 0, z + w]);
    }
    this.curves = [[range(41).map(i => [9.15 * sin(i * PI / 20), 52.5 + 9.15 * cos(i * PI / 20)]), 52.5],
      [range(21).map(i => -.92 + i * .092).map(a => [9.15 * sin(a), 11 + 9.15 * cos(a)]), 19]];
    this.mesh = this.netting();
    this.look([0, 5, 30], [0, 1, 0]);
  }

  /** Choose how much of the world is in view, as edges around the usual 960 by 640. */
  frame(w, h) {
    this.scale = min(h / H, w / 680);
    const x = w / this.scale / 2, y = h / this.scale / 2;
    this.edges = [W / 2 - x, H / 2 - y, W / 2 + x, H / 2 + y];
  }

  look(eye, target, shake = [0, 0]) {
    let f = eye.map((v, i) => target[i] - v);
    const size = hypot(...f);
    f = f.map(v => v / size);
    const across = hypot(f[0], f[2]), r = [-f[2] / across, 0, f[0] / across];
    this.eye = eye;
    this.right = r;
    this.up = [-r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1]];
    this.forward = f;
    this.shake = shake;
  }

  view(x, y, z) {
    x -= this.eye[0]; y -= this.eye[1]; z -= this.eye[2];
    const { right: r, up: u, forward: f } = this;
    return [x * r[0] + z * r[2], x * u[0] + y * u[1] + z * u[2], x * f[0] + y * f[1] + z * f[2]];
  }

  depth(x, z) { return this.view(x, 1, z)[2]; }
  zoom(depth) { return FOCUS / max(NEAR, depth); }
  screen([a, b, depth]) {
    const k = FOCUS / max(NEAR, depth);
    return [W / 2 + a * k + this.shake[0], H / 2 - b * k + this.shake[1]];
  }
  project(x, y, z) { return this.screen(this.view(x, y, z)); }

  /** One line for each side of the net, passing along every string. */
  netting() {
    const sheet = (corner, across, down, n, m) => {
      const path = [], at = (i, j) => corner.map((v, k) => v + across[k] * i / n + down[k] * j / m), back = n % 2 === 0;
      for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) path.push(at(i, i % 2 ? m - j : j));
      for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) path.push(at(j % 2 ? i : n - i, back ? m - j : j));
      return path;
    };
    return [sheet([-3.66, 2.44, 0], [0, 0, -2], [0, -2.44, 0], 3, 5), sheet([-3.66, 2.44, -2], [7.32, 0, 0], [0, -2.44, 0], 16, 6),
      sheet([3.66, 2.44, -2], [0, 0, 2], [0, -2.44, 0], 3, 5), sheet([-3.66, 2.44, -2], [7.32, 0, 0], [0, 0, 2], 16, 2)];
  }

  /** A row of supporters, grouped by shirt so that each group is a single shape. */
  crowd(colours, start, end, count) {
    const groups = new Map();
    for (let i = 0; i < count; i++) {
      const t = (i + this.rng.uniform(.2, .8)) / count, colour = this.rng.choice(colours);
      if (!groups.has(colour)) groups.set(colour, []);
      groups.get(colour).push([start.map((v, k) => v + (end[k] - v) * t), this.rng.next() < .35]);
    }
    for (const [colour, people] of groups)
      this.things.push({ people, colour: blend(colour, '#222a32', .12), skin: this.rng.choice(SKINS), start: this.rng.uniform(0, 2 * PI) });
    // Seats in front of the row.
    this.things.push({ colour: '#1a2027', corners: [[start, -1.35], [end, -1.35], [end, -.85], [start, -.85]].map(([[x, y, z], dy]) => [x, y + dy, z]) });
  }

  draw(c, t, noise) {
    const [left, top, right, bottom] = this.edges;
    const horizon = max(-H, min(H, H / 2 + FOCUS * this.forward[1] / max(.05, hypot(this.forward[0], this.forward[2]))));
    box(c, left, top, right, bottom, this.sky[0]);
    this.sky.forEach((colour, i) => box(c, left, horizon - H + i * H / 8, right, i === 7 ? bottom : horizon - H + (i + 1) * H / 8 + 1, colour));
    for (const thing of this.things) {
      if (thing.corners) poly(c, this.cut(thing.corners.map(p => this.view(...p))), thing.colour);
      else this.cheer(c, t, noise, thing);
    }
    for (const [points, z] of this.curves) {
      const path = points.map(([x, z]) => this.view(x, .01, z)).filter(p => p[2] > NEAR).flatMap(p => this.screen(p)), d = this.depth(0, z);
      line(c, path, '#dff0e4', d > NEAR ? max(1, .13 * this.zoom(d)) : 2);
    }
    const spot = this.depth(0, 11);
    if (spot > NEAR) {
      const [x, y] = this.project(0, .01, 11), k = this.zoom(spot) * .14;
      oval(c, x - k, y - k * .4, x + k, y + k * .4, '#dff0e4');
    }
    this.goal(c, t);
  }

  cheer(c, t, noise, { people, colour, skin, start }) {
    const [left, top, right, bottom] = this.edges, hop = abs(sin(t * 8 + start)) * noise, seen = [];
    c.fillStyle = colour;
    c.beginPath();
    for (const [[x, y, z], arms] of people) {
      const p = this.view(x, y + hop, z);
      if (p[2] < 4) continue;
      const [X, Y] = this.screen(p), k = FOCUS / p[2];
      if (X < left - 40 || X > right + 40 || Y < top - 40 || Y > bottom + 90) continue;
      const w = .5 * k, h = 1.1 * k, foot = Y + (1.1 + hop) * k;
      c.moveTo(X - w, foot);
      if (arms && noise > .3) {
        for (const [a, b] of [[-w, -h * .95], [-w * .55, -h * .95], [-w * .5, 0], [w * .5, 0], [w * .55, -h * .95], [w, -h * .95]]) c.lineTo(X + a, Y + b);
      } else for (const [a, b] of [[-w, .1 * h], [-w * .6, 0], [w * .6, 0], [w, .1 * h]]) c.lineTo(X + a, Y + b);
      c.lineTo(X + w, foot);
      seen.push([X, Y, .3 * k]);
    }
    c.fill();
    c.fillStyle = skin;
    c.beginPath();
    for (const [x, y, r] of seen) {
      c.moveTo(x, y);
      for (const [a, b] of [[-1, -.5], [-1, -1.5], [-.4, -2.1], [.4, -2.1], [1, -1.5], [1, -.5]]) c.lineTo(x + a * r, y + b * r);
    }
    c.fill();
  }

  goal(c, t) {
    if (this.depth(0, -2) < NEAR + 1) return;
    let push = 0;
    if (this.hit) {
      const s = t - this.hit.at, force = this.hit.force;
      push = s > .05 ? force * max(0, 1 - s / 1.1) * cos(min(s, 1.1) * 9) : force * s / .05;
    }
    const k = this.zoom(this.depth(0, 0));
    for (const sheet of this.mesh)
      line(c, sheet.flatMap(([x, y, z]) => this.project(x, y,
        push && z < -1 ? z - push * Math.exp(-((x - this.hit.x) ** 2 + (y - this.hit.y) ** 2) / 1.6) : z)), '#e6efe9', max(.8, .022 * k), 'butt');
    line(c, [[-3.72, 0], [-3.72, 2.5], [3.72, 2.5], [3.72, 0]].flatMap(([x, y]) => this.project(x, y, 0)), WHITE, max(2, .13 * k));
  }

  /** Trim a shape at the camera, since anything behind it cannot be projected. */
  cut(points) {
    const out = [];
    points.forEach((p, i) => {
      const q = points[(i || points.length) - 1];
      if (p[2] > NEAR !== q[2] > NEAR) {
        const s = (NEAR - q[2]) / (p[2] - q[2]);
        out.push(...this.screen(q.map((v, k) => v + (p[k] - v) * s)));
      }
      if (p[2] > NEAR) out.push(...this.screen(p));
    });
    return out;
  }
}

/** Follows a list of flights and carries, worked out from the time alone. */
export class Ball {
  constructor(start, moves) { Object.assign(this, { start, moves }); }

  /** A move is [end, x, y, z, rise, bend] for a flight or [end, player] for a dribble. */
  at(t) {
    let here = this.start, begin = 0;
    for (const move of this.moves) {
      const end = move[0], s = min(1, max(0, (t - begin) / (end - begin))), [x, y, z] = here;
      if (move.length === 2) {
        const player = move[1], now = min(t, end), [px, pz] = player.at(now), [vx, vz] = player.motion(now), speed = max(.01, hypot(vx, vz));
        const ahead = .62 + .42 * abs(sin(now * 8)) * min(1, speed / 7), join = min(1, (now - begin) / .12);
        const goal = [px + vx / speed * ahead, .13, pz + vz / speed * ahead];
        here = here.map((v, i) => v + (goal[i] - v) * join);
      } else {
        const [, X, Y, Z, rise, bend] = move, bow = 4 * s * (1 - s);
        here = [x + (X - x) * s + bend * bow, y + (Y - y) * s + rise * bow, z + (Z - z) * s];
      }
      if (t < end) return here;
      begin = end;
    }
    return here;
  }

  move(stage, t) {
    this.t = t;
    this.stage = stage;
    this.now = this.at(t);
    this.depth = stage.depth(this.now[0], this.now[2]);
  }

  shadow(c, fire) {
    const { stage, now: [x, y, z] } = this, d = stage.view(x, y, z)[2];
    if (d < NEAR) return;
    const [X, Y] = stage.project(x, .01, z), flat = max(.05, .17 - .01 * y) * FOCUS / d;
    oval(c, X - flat * 1.3, Y - flat * .45, X + flat * 1.3, Y + flat * .45, stage.shade);
  }

  paint(c, colour = WHITE, fire = false) {
    const { stage, now, t } = this, p = stage.view(...now);
    if (p[2] < NEAR) return;
    const [X, Y] = stage.screen(p), r = (fire ? .42 : .17) * FOCUS / p[2];
    // The trail narrows through the last few places the ball has been.
    const left = [], right = [];
    let last = [X, Y];
    for (let i = 0; i < 8; i++) {
      const q = stage.view(...this.at(t - i * .022));
      if (q[2] < NEAR) break;
      const [x, y] = stage.screen(q), w = r * (1 - i / 8) * .9, dx = x - last[0], dy = y - last[1], n = hypot(dx, dy) || 1;
      left.push(x - dy / n * w, y + dx / n * w);
      right.unshift(x + dy / n * w, y - dx / n * w);
      last = [x, y];
    }
    const speed = hypot(...this.at(t - .05).map((v, i) => now[i] - v)) / .05;
    if (speed > 13 && left.length > 4) poly(c, [...left, ...right], colour);
    drawBall(c, X, Y, r, -t * (speed > 2 ? 14 : 0));
  }
}

export function drawBall(c, x, y, r, turn) {
  oval(c, x - r * 1.12, y - r * 1.12, x + r * 1.12, y + r * 1.12, INK);
  oval(c, x - r, y - r, x + r, y + r, WHITE);
  for (let i = 0; i < 6; i++) {
    // One pentagon in the middle and five partly hidden around the edge.
    const a = turn + i * 2 * PI / 5, far = i === 5 ? 0 : .8 * r, size = (i === 5 ? .34 : .24) * r;
    const X = x + far * cos(a), Y = y + far * sin(a);
    poly(c, range(5).flatMap(k => [X + size * cos(a + k * 2 * PI / 5), Y + size * sin(a + k * 2 * PI / 5)]), INK);
  }
}
