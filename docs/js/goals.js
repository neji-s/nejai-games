// The goal shown for each tier of answer, and the miss. Matches awaydays/goals.py.
//
// Each scene is a script: where players run and when they act, where the ball goes, and where the
// camera looks. Times are in seconds. Gerrard's and Maradona's goals follow match reports of the
// real ones, shortened to fit. Their exact positions are approximate.
import {
  INK, WHITE, SKINS, sin, cos, abs, min, max, PI, clamp, smooth, range, blend, distance, readable, randomness, poly, line, box, oval, pill, text, measure, fit,
} from './draw.js';
import { W, H, Stage, Player, Ball, between, drawBall } from './stage.js';

const KEEPER = ['#c6f23c', '#151822', '#151822', '#c6f23c'], OTHER_KEEPER = ['#ff8a2a', '#151822', '#151822', '#ff8a2a'];
const AWAY = 'Only the away end knows';

const strip = (shirt, trim, shorts, socks) => [shirt, trim, shorts || trim, socks || shirt];

function tapIn(us, them, rng) {
  const m = rng.choice([-1, 1]);
  const scorer = new Player(us, [[0, -7 * m, 15], [.9, -3.2 * m, 5.6], [1.5, -1.5 * m, 2.5], [1.95, -1.7 * m, 1.7], [2.6, -4.4 * m, 5.4], [4, -9 * m, 14]], [[1.35, 'tap'], [2.1, 'cheer']], { number: '9', skin: rng.whole(0, 4) });
  const winger = new Player(us, [[0, 18 * m, 17], [.8, 14.5 * m, 5.6], [1.3, 14 * m, 4.4], [3.4, 6 * m, 7]], [[.65, 'kick'], [1.8, 'cheer']], { number: '7', skin: rng.whole(0, 4) });
  return {
    players: [
      scorer,
      winger,
      new Player(them, [[0, 21 * m, 19], [.9, 16.6 * m, 7.4], [1.5, 15.5 * m, 6], [3, 14 * m, 6]], [[1.9, 'slump']], { number: '3', skin: 1 }),
      new Player(them, [[0, -3 * m, 14.5], [1, -.6 * m, 6.4], [1.5, -.4 * m, 4.2], [2, -.5 * m, 3.6]], [[1.2, 'slide']], { number: '5' }),
      new Player(them, [[0, 4 * m, 13], [1.2, 3.6 * m, 7], [2.4, 2.6 * m, 5.5]], [[1.8, 'slump']], { number: '6', skin: 2 }),
      new Player(OTHER_KEEPER, [[0, 1.8 * m, 1.3], [.7, 3.2 * m, 2], [1.15, 4 * m, 2.6], [1.5, 4.4 * m, 2.8]], [[0, 'ready'], [.85, m > 0 ? 'left' : 'right']], { number: '1' }),
    ],
    ball: [[17.4 * m, .13, 16.4], [[.85, winger], [1.55, -1.9 * m, .13, 1.9, .1, 0], [1.75, -2.3 * m, .45, -1.7, 0, 0], [2.1, -2.3 * m, .13, -1.6, 0, 0]]],
    camera: [[0, 12.5 * m, 2.6, 28, 15.5 * m, 1.1, 12], [.75, 8 * m, 2.6, 18, 10.5 * m, 1.1, 4], [1.5, -.6 * m, 2.2, 10.6, -.9 * m, 1, 0], [2.4, -1.4 * m, 2.2, 10.6, -1.8 * m, .9, 0]],
    goal: 1.72,
    hit: [-2.3 * m, .5, .5],
    slow: [[1.42, 1.6, .5]],
    captions: [[0, 'Square it...'], [1.3, 'Surely...']],
  };
}

function solid(us, them, rng) {
  const m = rng.choice([-1, 1]);
  const scorer = new Player(us, [[0, -17 * m, 32], [.7, -14.6 * m, 25], [1.15, -11.6 * m, 21.4], [1.75, -7 * m, 19], [2.1, -5.6 * m, 18], [2.7, -5.4 * m, 17.6], [5.4, -13 * m, 28]], [[1.72, 'kick'], [2.75, 'cheer']], { number: '11', skin: rng.whole(0, 4) });
  return {
    players: [
      scorer,
      new Player(them, [[0, -12 * m, 20], [.75, -13.4 * m, 21.6], [1.2, -14.2 * m, 22], [2, -14.4 * m, 22]], [[.8, 'slide']], { number: '2', skin: 2 }),
      new Player(them, [[0, -4 * m, 14], [1.2, -7 * m, 14.6], [1.9, -7.6 * m, 15]], [[1.8, 'slide'], [2.8, 'slump']], { number: '4' }),
      new Player(them, [[0, 9 * m, 12], [1.8, 8 * m, 11], [3, 7 * m, 8]], [[2.7, 'slump']], { number: '5', skin: 1 }),
      new Player(us, [[0, 9 * m, 24], [1.8, 7 * m, 13], [3.4, 5.6 * m, 9]], [[2.7, 'cheer']], { number: '9', skin: 3 }),
      new Player(OTHER_KEEPER, [[0, -1.4 * m, 1.6], [1.8, -.7 * m, 1.6], [2.1, .2 * m, 1.4], [2.6, 1.7 * m, 1.1]], [[0, 'ready'], [2.08, m > 0 ? 'right' : 'left']], { number: '1' }),
    ],
    ball: [[-16.5 * m, .13, 31], [[1.92, scorer], [2.62, 3.05 * m, 1.95, 0, .75, 2.1 * m], [2.75, 3 * m, 1.4, -1.8, 0, 0], [3.2, 2.8 * m, .13, -1.5, 0, 0]]],
    camera: [[0, -15 * m, 3.4, 43, -10 * m, 1, 18], [1.1, -12 * m, 2.8, 33, -7 * m, 1.1, 12], [1.9, -6.6 * m, 2.2, 26, -1.2 * m, 1.3, 0], [2.6, -.2 * m, 2.1, 14.4, 1.6 * m, 1.2, 0], [3.4, -.2 * m, 2.1, 14, 1.6 * m, 1, 0]],
    goal: 2.66,
    hit: [3 * m, 1.8, .9],
    slow: [[1.84, 2.05, .45]],
    captions: [[0, 'Cuts inside...'], [1.55, 'Shoots...']],
  };
}

/** Liverpool v West Ham, FA Cup final, 13 May 2006. A half-cleared cross and a low 30-yard volley. */
function gerrard(us, them, rng) {
  const [red, white] = [strip('#d3132b', WHITE, '#d3132b', '#d3132b'), strip('#ffffff', '#7a263a', WHITE, WHITE)];
  const scorer = new Player(red, [[0, 8.5, 42], [1.1, 7, 38.5], [1.9, 4.4, 32.6], [2.25, 3.7, 31.2], [2.9, 3.6, 29.8], [3.5, 4.4, 28.5], [5.6, 14, 36]], [[1.98, 'kick'], [3.5, 'cheer']], { number: '8', hair: 0 });
  const cross = new Player(red, [[0, -24.5, 24], [.35, -23.6, 21.5], [1.5, -21, 21], [4, -10, 16]], [[.02, 'kick'], [3.4, 'cheer']], { number: '6', hair: 2 });
  const header = new Player(white, [[0, -1, 13], [.75, .4, 10.8], [1.6, 2.4, 10], [3.5, 3.6, 8]], [[.62, 'head'], [3.2, 'slump']], { number: '4', skin: 2 });
  return {
    players: [
      scorer,
      cross,
      header,
      new Player(red, [[0, 2.6, 13], [.8, 1.6, 11.6], [2, 1.5, 12], [4, 4, 15]], [[.66, 'head'], [3.4, 'cheer']], { number: '15', hair: 2 }),
      new Player(white, [[0, -4, 17], [1.4, 5.4, 20], [2.3, 7.4, 25], [3.2, 7.6, 26]], [[2.1, 'slide'], [3.6, 'slump']], { number: '16' }),
      new Player(white, [[0, 8, 16], [2, 6.4, 18.5], [3.4, 6.4, 18.5]], [[3.2, 'slump']], { number: '5', skin: 1 }),
      new Player(red, [[0, -9, 14], [2, -7.6, 16], [4.4, 2, 18]], [[3.3, 'cheer']], { number: '14', skin: 1 }),
      new Player(['#e8c22e', '#151822', '#151822', '#e8c22e'], [[0, -.6, 1.6], [2.2, .1, 1.4], [2.6, -.5, 1.3], [3.2, -2.3, 1]], [[0, 'ready'], [2.56, 'left']], { number: '1', skin: 3 }),
    ],
    ball: [[-23.2, .15, 20.8], [[.22, -23.2, .15, 20.8, 0, 0], [.92, .6, 2.45, 10.5, 3.2, 0], [1.75, 3.9, .13, 28.8, 3.4, 0], [2.18, 3.95, .42, 30.4, .45, 0], [2.95, -3.2, .42, 0, .35, -.5], [3.06, -3.1, .5, -1.8, 0, 0], [3.5, -2.9, .13, -1.5, 0, 0]]],
    camera: [[0, -16.5, 2.6, 33, -21.5, 1.4, 18], [.45, -13, 2.8, 31, -13, 2.6, 16], [.95, -1.5, 2.9, 25, .6, 2.3, 9], [1.5, 4.6, 3, 36, 2.2, 2.6, 20], [2.05, 5.6, 1.7, 37.5, 1.6, 1.6, 14], [2.45, 4.4, 1.7, 31, -.8, 1.1, 0], [3, -.4, 1.5, 13, -2.4, .8, 0], [3.6, -.6, 1.6, 12.6, -2.4, .7, 0]],
    goal: 2.98,
    hit: [-3.1, .5, 1.5],
    slow: [[1.95, 2.35, .32]],
    title: 'FA Cup final, 2006',
    captions: [[0, 'Riise swings it in'], [.95, 'Half cleared...'], [1.85, 'Gerrard!']],
    colours: ['#d3132b', '#d3132b', '#7a263a', '#84c5ea', '#ffffff'],
  };
}

/** Argentina v England, World Cup quarter-final, 22 June 1986. */
function maradona(us, them, rng) {
  const [blue, white] = [strip('#24408f', '#ffffff', '#15181d', WHITE), strip('#ffffff', '#1c2f6b', '#1c2f6b', '#1c2f6b')];
  const ten = new Player(blue, [[0, 12.4, 57.5], [.4, 12.9, 58.3], [.8, 14.3, 57], [1.3, 16, 52], [2.1, 17, 44], [2.8, 15.4, 36.5], [3.5, 12.4, 29], [4.1, 10.6, 23], [4.7, 11.6, 16.6], [5.3, 9.4, 10.4], [5.75, 8.7, 6.4], [6.1, 7.2, 4.2], [6.5, 6.2, 2.9], [7.1, 8, 4.4], [9, 15, 13]], [[6, 'tap'], [6.95, 'cheer']], { number: '10', skin: 1, hair: 1, mop: true });
  return {
    players: [
      ten,
      new Player(white, [[0, 10.6, 54], [.55, 12.2, 56.6], [1.2, 12.2, 55.4], [2.6, 10, 49], [4, 8, 45]], [], { number: '20', hair: 2 }),
      new Player(white, [[0, 15.8, 60], [.7, 15.2, 59], [1.3, 14.6, 55], [2.4, 12.6, 46], [3.6, 9.6, 38], [5, 7, 34]], [], { number: '16', hair: 2 }),
      new Player(white, [[0, 8, 33], [1.8, 12, 35], [2.5, 16.4, 37], [2.85, 17.8, 36], [3.4, 16.8, 33], [4.6, 13.6, 20], [5.6, 10.4, 9], [6.15, 8.4, 5.6], [6.7, 7.9, 4.6]], [[2.45, 'slide'], [3.05, 'run'], [6.05, 'slide']], { number: '6', hair: 3 }),
      new Player(white, [[0, 5, 19], [2.8, 7, 20], [3.8, 9.2, 21], [4.3, 9.3, 19.6], [4.7, 9.1, 19]], [[3.95, 'slide']], { number: '14', hair: 0 }),
      new Player(['#b9c0c7', '#151822', '#1c2f6b', '#b9c0c7'], [[0, .6, 1.5], [4.4, 2, 2.4], [5.3, 6.4, 7], [5.7, 7.2, 7.2], [6.4, 7.3, 7.2]], [[0, 'ready'], [4.6, 'run'], [5.3, 'left']], { number: '1', hair: 0 }),
      new Player(blue, [[0, -2, 54], [3, -3, 33], [6, -4, 13], [8, -1, 8]], [[6.8, 'cheer']], { number: '11', hair: 2 }),
      new Player(blue, [[0, 3, 60], [3, 3, 42], [6, -1, 19], [8, 1, 10]], [[6.8, 'cheer']], { number: '7', hair: 0 }),
      new Player(white, [[0, -4, 24], [3, -2, 22], [6, 0, 8], [7, 1, 5]], [[6.8, 'slump']], { number: '2', hair: 1 }),
    ],
    ball: [[12.6, .13, 58.9], [[6.18, ten], [6.55, 1.4, .2, 0, .12, 0], [6.7, .4, .3, -1.7, 0, 0], [7.1, .3, .13, -1.5, 0, 0]]],
    camera: [[0, 16, 3.6, 67, 12.5, 1, 54], [1.1, 17, 3.6, 64, 15, 1.1, 50], [2.1, 18, 3.3, 53.5, 15.8, 1.1, 40], [2.9, 16.6, 3.1, 45, 13.4, 1.1, 30], [4.1, 12.8, 3, 31.5, 9.8, 1, 18], [5.2, 10.6, 2.7, 19.6, 6.8, 1, 4], [6.2, 7, 2.4, 13.8, 4.6, .9, 1], [7.2, 6, 2.3, 12.8, 4.4, .8, 1]],
    goal: 6.58,
    hit: [.8, .4, .7],
    slow: [[.35, .95, .6], [5.98, 6.4, .45]],
    title: 'World Cup quarter-final, 1986',
    captions: [[0, 'Maradona, in his own half'], [.75, 'Past Beardsley'], [1.25, 'Past Reid'], [2.75, 'Past Butcher'], [4.15, 'Past Fenwick'], [5.45, 'Past Shilton'], [6.1, 'Past Butcher again']],
    colours: ['#8ec5ee', '#ffffff', '#8ec5ee', '#2f9a55', '#e0b13c', '#d3263f'],
    sky: ['#3f86d6', '#c8e4f5'],
    grass: ['#49a349', '#3f9641'],
  };
}

/** Act one of the perfect answer: the keeper has nowhere to go but up. */
function ownBox(us, them, rng) {
  const keeper = new Player(KEEPER, [[0, -.4, 4.2], [.7, .1, 5], [1.6, .1, 5]], [[0, 'ready'], [.72, 'overhead']], { number: '1', skin: rng.whole(0, 4) });
  return {
    players: [
      new Player(them, [[0, -7, 17], [.8, -3.4, 9.6], [1.3, -1.8, 7.6], [2, -1.6, 7.4]], [[1.55, 'look']], { number: '9', skin: 2 }),
      new Player(them, [[0, 7, 18], [.8, 4, 10.4], [1.3, 2.4, 8], [2, 2.2, 7.8]], [[1.55, 'look']], { number: '10' }),
      new Player(us, [[0, -11, 12], [1.4, -7, 8.4], [2, -6.6, 8.2]], [[1.5, 'look']], { number: '5', skin: 1 }),
      new Player(us, [[0, 11, 13], [1.4, 7, 9.4], [2, 6.8, 9.2]], [[1.5, 'look']], { number: '6' }),
      keeper,
    ],
    ball: [[1.4, .13, 19], [[.6, .3, .13, 7.2, .3, 0], [1.22, .1, 2.45, 5.2, .7, 0], [1.75, 1.2, 34, 33, 0, 0]]],
    camera: [[0, 2, 3.2, 24, 0, 1.2, 4], [1.1, .8, 1.7, 14.5, 0, 1.9, 4], [1.35, .8, 1.7, 14.5, .1, 3.4, 4], [1.75, 1, 1.9, 14.5, .5, 20, 10]],
    goal: null,
    end: 1.72,
    hit: null,
    slow: [[1, 1.32, .4]],
    captions: [[0, 'Your keeper is in trouble...'], [1.05, 'He is NOT...']],
  };
}

/** The last act: the ball returns from space at the other end. */
function comet(us, them, rng) {
  return {
    players: [
      new Player(KEEPER, [[0, -3, 40], [1.2, -3, 40], [3.6, 2, 54]], [[1.15, 'cheer']], { number: '1', skin: 1 }),
      new Player(them, [[0, -7, 13], [.6, -6.6, 12]], [[0, 'look'], [.75, 'duck']], { number: '3', skin: 1 }),
      new Player(them, [[0, -2.6, 10.5], [.6, -2.8, 10]], [[0, 'look'], [.72, 'duck']], { number: '4' }),
      new Player(them, [[0, 3.4, 11], [.6, 3.6, 10.4]], [[0, 'look'], [.78, 'duck']], { number: '5', skin: 2 }),
      new Player(us, [[0, 8, 16], [1.1, 7.6, 15.4], [2.6, 5, 12]], [[0, 'look'], [1.25, 'cheer']], { number: '9', skin: 3 }),
      new Player(us, [[0, -10, 18], [1.1, -9.4, 17], [2.6, -5, 13]], [[0, 'look'], [1.3, 'cheer']], { number: '7' }),
      new Player(OTHER_KEEPER, [[0, .2, 1.7], [.95, .3, 1.5], [1.2, .3, -1.1], [3, .3, -1.2]], [[0, 'look'], [.6, 'ready'], [1, 'blown']], { number: '1' }),
    ],
    ball: [[-26, 58, 70], [[.35, -26, 58, 70, 0, 0], [1.05, .2, 1.3, 0, 0, 0], [1.12, .3, 1.2, -1.8, 0, 0], [1.5, .3, .2, -1.7, 0, 0]]],
    camera: [[0, 1.5, 1.5, 24, 0, 2.6, 0], [.9, 1.2, 1.7, 20, 0, 1.8, 0], [1.3, .8, 2, 16, 0, 1.4, 0], [3.2, .4, 3.4, 19, 0, 1.8, 2]],
    goal: 1.03,
    hit: [.3, 1.3, 2.4],
    slow: [[.82, 1.2, .4]],
    fire: true,
    captions: [[0, 'Hang on...']],
  };
}

function offTarget(us, them, rng) {
  const m = rng.choice([-1, 1]);
  const shooter = new Player(us, [[0, 3.4 * m, 27], [.75, 1.2 * m, 22], [1.05, .9 * m, 21], [2, .8 * m, 20.4]], [[.62, 'kick'], [1.5, 'slump']], { number: '9', skin: rng.whole(0, 4) });
  return {
    players: [
      shooter,
      new Player(them, [[0, -3 * m, 14], [.9, -1.4 * m, 16], [1.8, -1.4 * m, 16]], [[.7, 'slide']], { number: '5', skin: 1 }),
      new Player(them, [[0, 6 * m, 12], [1.8, 5 * m, 12]], [], { number: '4' }),
      new Player(OTHER_KEEPER, [[0, -.3, 1.5], [1, 0, 1.4], [1.5, .8 * m, 1.2]], [[0, 'ready'], [.92, m > 0 ? 'right' : 'left']], { number: '1' }),
    ],
    ball: [[2.6 * m, .13, 25.6], [[.82, shooter], [1.2, .9 * m, 2.5, 0, .3, 0], [1.75, 3.05 * m, 2.15, 26.9, 1.2, 0]]],
    camera: [[0, 5 * m, 2.4, 33, 1.4 * m, 1.2, 8], [1.1, 3.2 * m, 2.1, 28, .5 * m, 1.6, 0], [1.8, 3.2 * m, 2.1, 28, .5 * m, 1.6, 0]],
    goal: 1.73,
    hit: null,
    slow: [[1.35, 1.7, .6]],
    captions: [[0, 'Shoots...'], [1.2, 'Off the bar...']],
  };
}
const SCENES = {
  'Tap-in': [tapIn], 'Solid finish': [solid], 'Worldie': [gerrard], 'Puskas worthy': [maradona],
  [AWAY]: [ownBox, 'space', comet], miss: [offTarget],
};
const JOLT = { miss: 26, 'Tap-in': 5, 'Solid finish': 9, 'Worldie': 16, 'Puskas worthy': 12, [AWAY]: 34 };
const SPACE_LINES = [[0, 'It is still going up'], [.95, 'Do they know it is offside?'], [1.9, 'Volleyed back by the away end!'], [2.75, 'It is coming back']];

/** Plays the goal for one answer. tier is null for a miss. */
export class Goal {
  constructor(canvas, { points, tier, colour, shirts, kits, scarves, land, done }) {
    Object.assign(this, { canvas, points, tier, colour, shirts, land, done });
    this.c = canvas.getContext('2d');
    this.rng = randomness();
    this.us = strip(...shirts);
    // Opponents wear something that can't be confused with these shirts.
    this.them = strip(...kits[this.rng.choice(scarves.filter(s => distance(kits[s][0], shirts[0]) > 330))]);
    this.acts = [...SCENES[tier || 'miss']];
    this.jolt = 0;
    this.nextAct();
    this.last = performance.now();
    this.frame = this.frame.bind(this);
    this.handle = requestAnimationFrame(this.frame);
  }

  stop() { cancelAnimationFrame(this.handle); }

  nextAct() {
    this.t = 0;
    this.act = this.acts.shift();
    if (this.act === 'space') {
      this.space = new Space(this.rng, this.shirts, this.colour);
      this.script = { captions: SPACE_LINES, slow: [] };
      return;
    }
    const s = this.script = this.act(this.us, this.them, this.rng);
    this.stage = new Stage(this.rng, s.colours || [this.us[0], this.us[0], this.us[0], this.us[1], this.them[0]], s.sky, s.grass);
    this.ball = new Ball(...s.ball);
  }

  frame(now) {
    let dt = clamp((now - this.last) / 1000, 0, .06);
    this.last = now;
    for (const [start, end, rate] of this.script.slow) if (start <= this.t && this.t < end) dt *= rate;
    this.t += dt;
    if (this.play(dt, now)) this.handle = requestAnimationFrame(this.frame);
    else this.done();
  }

  /** Draw one frame. Returns false once the last act is over. */
  play(dt, now) {
    const { c, script: s } = this, [w, h, dpr] = fit(this.canvas);
    if (this.act !== 'space' && s.goal === null && this.t >= s.end) {
      this.nextAct();
      return this.play(0, now);
    }
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (this.act === 'space') {
      if (!this.space.draw(c, this.t, w, h)) {
        this.nextAct();
        return this.play(0, now);
      }
    } else this.pitch(dt, w, h, now);
    this.words(w, h, now);
    return !this.arrived || now - this.arrived < (this.tier === null ? 1000 : this.tier === AWAY ? 2300 : 1900);
  }

  pitch(dt, w, h, now) {
    const { c, script: s, stage, ball, tier, rng } = this;
    let t = this.t;
    this.jolt = max(0, this.jolt - dt * (tier === AWAY ? 30 : 38));
    if (this.arrived && !tier) t = s.goal;
    let view = between(s.camera, t);
    if (this.arrived && tier && t > s.goal + .6) {
      // Cut from the net to the scorer, who runs towards the camera.
      const [x, z] = s.players[0].at(t);
      view = [x * .93, 1.5, z + 6.2, x, .5, z];
    }
    stage.frame(w, h);
    stage.look(view.slice(0, 3), view.slice(3), [rng.uniform(-1, 1) * this.jolt, rng.uniform(-1, 1) * this.jolt]);
    c.save();
    c.translate(w / 2, h / 2);
    c.scale(stage.scale, stage.scale);
    c.translate(-W / 2, -H / 2);
    stage.draw(c, t, tier ? (this.arrived ? .5 : .16) : .1);
    ball.move(stage, t);
    ball.shadow(c, s.fire);
    for (const player of s.players) player.move(stage, t, dt, ball.now);
    for (const thing of [...s.players, ball].sort((a, b) => b.depth - a.depth)) {
      if (thing === ball) ball.paint(c, s.fire ? '#ff8a2a' : WHITE, s.fire && t < 1.1);
      else thing.paint(c);
    }
    c.restore();
    if (s.goal !== null && t >= s.goal && !this.arrived) this.score(w, h, now);
  }

  score(w, h, now) {
    const { script: s, rng } = this;
    this.arrived = now;
    this.land();
    if (s.hit) this.stage.hit = { x: s.hit[0], y: s.hit[1], at: this.t, force: s.hit[2] };
    this.jolt = JOLT[this.tier || 'miss'];
    if (this.tier) {
      const colours = [this.colour, WHITE, this.us[0], this.us[1]];
      this.bits = range(60).map(() => [w / 2, h * .4, rng.uniform(-420, 420), rng.uniform(-480, 90), rng.uniform(3, 7), rng.choice(colours)]);
      return;
    }
    // Crack the screen where the ball hits it.
    const [X, Y] = this.stage.project(...this.ball.now), scale = this.stage.scale;
    const hit = [w / 2 + (X - W / 2) * scale, h / 2 + (Y - H / 2) * scale];
    this.cracks = range(15).map(i => {
      let angle = i * 2 * PI / 15 + rng.uniform(-.15, .15), [x, y] = hit;
      const path = [x, y];
      for (let k = 0; k < 5; k++) {
        const step = rng.uniform(.08, .24) * max(w, h) * .65;
        angle += rng.uniform(-.28, .28);
        path.push(x += step * cos(angle), y += step * sin(angle));
      }
      return path;
    });
  }

  /** Captions and the verdict, sized for the screen rather than the pitch. */
  words(w, h, now) {
    const { c, script: s } = this, size = clamp(w / 45, 15, 22), low = h - max(24, h * .05);
    if (s.title) {
      const wide = min(w - 32, size * 17);
      pill(c, 16, 16, wide, size * 2.2, INK);
      text(c, s.title, 16 + wide / 2, 16 + size * 1.1, size, WHITE, 'center', wide - size * 2);
    }
    if (!this.arrived) {
      const caption = [...s.captions].reverse().find(([start]) => this.t >= start)[1];
      const wide = measure(c, caption, size) + size * 3, x = w < 600 ? (w - wide) / 2 : 16;
      pill(c, x, low - size * 2.2 - (w < 600 ? 40 : 0), wide, size * 2.2, INK);
      text(c, caption, x + wide / 2, low - size * 1.1 - (w < 600 ? 40 : 0), size, WHITE, 'center', wide - size);
    }
    for (const path of this.cracks || []) {
      line(c, path, INK, 5);
      line(c, path, '#eef4f8', 2);
    }
    if (this.arrived) {
      const age = (now - this.arrived) / 1000, p = 1 - (1 - clamp(age / .3)) ** 3;
      for (const [x, y, vx, vy, r, colour] of this.bits || []) {
        const Y = y + vy * age + 520 * age * age;
        if (age < 1.9) box(c, x + vx * age - r, Y - r, x + vx * age + r, Y + r * .6, colour);
      }
      const tall = clamp(w * .13, 62, 120), y = h * .8, tilt = min(24, w * .02);
      poly(c, [0, y - (tall / 2 + tilt) * p, w, y - (tall / 2 + tilt * 1.6) * p, w, y + (tall / 2 + tilt) * p, 0, y + (tall / 2 + tilt * .8) * p], this.tier ? this.colour : '#ff6470');
      const pad = max(18, w * .05), big = tall * .72;
      if (this.tier) {
        const room = p > .8 ? text(c, `+${this.points}`, w - pad, y, min(big, w * .12), INK, 'right') : w * .25;
        const space = w - pad * 3 - room, grow = 1.5 - .5 * p, whole = measure(c, this.tier, big);
        if (whole < space * 1.5) text(c, this.tier, pad, y, big * grow, INK, 'left', space);
        else {
          // A long name on a narrow screen goes on two lines.
          const words = this.tier.split(' '), half = Math.ceil(words.length / 2), small = min(big * .5, big * space / whole * 1.7);
          text(c, words.slice(0, half).join(' '), pad, y - small * .55, small * grow, INK, 'left', space);
          text(c, words.slice(half).join(' '), pad, y + small * .55, small * grow, INK, 'left', space);
        }
      } else text(c, 'Off target', w / 2, y, big * (2 - p), INK, 'center', w - pad * 2);
    } else {
      const hint = w < 600 ? 'Tap to skip' : 'Tap or press Enter to skip';
      const wide = measure(c, hint, 14, 500) + 28, x = w < 600 ? (w - wide) / 2 : w - 16 - wide, y = low - (w < 600 ? 28 : 30);
      pill(c, x, y, wide, 30, INK);
      text(c, hint, x + wide / 2, y + 15, 14, WHITE, 'center', 0, 500);
    }
  }
}

/** The middle act: a tall painted sky that slides past the ball, up to the moon and back. */
class Space {
  constructor(rng, shirts, colour) {
    Object.assign(this, { rng, shirts, colour });
    this.sky = range(38).map(i => {
      const low = i * 110 - 420, t = clamp(low / 1500);
      return [low, low < 1500 ? blend('#4c86c9', '#141b3c', t) : blend('#141b3c', INK, min(1, (low - 1500) / 900))];
    });
    this.stars = range(150).map(() => [rng.uniform(-300, W + 300), rng.uniform(1500, 3900), rng.uniform(.8, 2.4)]);
    this.fans = [[3130, 14, 520], [3096, 16, 490]].map(([level, count, left]) => ({
      start: rng.uniform(0, 6),
      people: range(count).map(i => [left + i * 30, level, rng.choice(shirts), rng.choice(SKINS), rng.next() < .4]),
    }));
    this.streaks = range(18).map(() => [rng.uniform(0, W), rng.uniform(-H, H)]);
  }

  draw(c, t, w, h) {
    const UP = 1.75, REST = .42, DOWN = .75, TOP = 3140, BOOT = 3012;
    if (t >= UP + REST + DOWN) return false;
    let level, x, speed;
    if (t < UP) {
      const s = t / UP;
      level = TOP * (1 - (1 - s) ** 1.9);
      x = W / 2 + sin(s * 7) * 60 * (1 - s) - 60 * s;
      speed = (1 - s) ** .9;
    } else if (t < UP + REST) {
      // Down onto the boot at the front of the away end, and straight back.
      const s = (t - UP) / REST;
      [level, x, speed] = [TOP - (TOP - BOOT) * s * s, W / 2 - 60 - 22 * s, 0];
    } else {
      const s = min(1, (t - UP - REST) / DOWN);
      [level, x, speed] = [BOOT * (1 - s ** 1.7), W / 2 - 82 + 82 * s, -s];
    }
    const cam = level - (speed >= 0 ? 60 : -100 * min(1, -speed * 3));
    const scale = min(h / H, w / 640), left = W / 2 - w / scale / 2, right = W - left, top = H / 2 - h / scale / 2, bottom = H - top;
    const Y = l => 320 - l + cam;
    c.save();
    c.scale(scale, scale);
    c.translate(-left, -top);
    box(c, left, top, right, bottom, cam > 1700 ? INK : '#4c86c9');
    for (const [low, colour] of this.sky) {
      const a = Y(low + 111), b = Y(low);
      if (b > top && a < bottom) box(c, left, a, right, b, colour);
    }
    for (const [X, l, r] of this.stars) if (Y(l) > top && Y(l) < bottom) oval(c, X - r, Y(l) - r, X + r, Y(l) + r, WHITE);
    if (cam > 1500) this.moon(c, Y, t);
    for (const [l, X, size] of [[200, 200, 1.2], [330, 760, 1.5], [520, 420, 1], [700, 850, 1.2], [860, 140, 1.5], [1020, 640, 1.1]]) this.cloud(c, X, Y(l), size);
    this.plane(c, Y(1330));
    this.satellite(c, Y(2050));
    for (const streak of this.streaks) {
      streak[1] = (streak[1] + speed * 75) % (H + 300);
      line(c, [streak[0], streak[1] - 150, streak[0], streak[1] - 150 + 230 * abs(speed)], '#c9d6e2', 2, 'butt');
    }
    const y = Y(level), r = 30;
    poly(c, [x - r * .95, y, x + r * .95, y, x, y + speed * 300 + (speed >= 0 ? r : -r)], speed >= 0 ? this.colour : '#ff8a2a');
    if (cam > 1500) {
      // Swing the volleying fan's leg as the ball drops.
      const swing = 1.1 - 2.9 * clamp((t - UP - REST + .15) / .16);
      line(c, [470, Y(3010), 470 - 62 * sin(-swing), Y(3010) + 62 * cos(swing)], '#eef2f6', 17);
    }
    drawBall(c, x, y, r, -t * 14);
    c.restore();
    return true;
  }

  cloud(c, x, y, size) {
    for (const [dx, dy, r] of [[-70, 0, 32], [-30, 14, 46], [24, 18, 54], [72, 2, 36]])
      oval(c, x + (dx - r) * size, y - (dy + r * .72) * size, x + (dx + r) * size, y - (dy - r * .72) * size, '#dfe7f2');
  }

  plane(c, y) {
    c.save();
    c.translate(210, y);
    line(c, [420, 0, 560, 0], '#cfd8e2', 2);
    box(c, 90, -32, 420, 32, WHITE);
    text(c, 'SCENES', 255, 0, 38, '#d3263f', 'center');
    poly(c, [560, -4, 585, -15, 690, -15, 716, 2, 690, 15, 590, 13], '#e63946');
    poly(c, [560, -4, 548, -40, 570, -40, 592, -12], '#e63946');
    poly(c, [630, 2, 662, 2, 640, 36, 612, 36], '#b42532');
    c.restore();
  }

  satellite(c, y) {
    line(c, [170, y, 350, y], '#8b98a5', 5);
    for (const x of [170, 290]) {
      box(c, x - 1, y - 25, x + 61, y + 25, '#a9c4ff');
      box(c, x + 1, y - 23, x + 59, y + 23, '#3a6fd8');
    }
    box(c, 238, y - 26, 282, y + 26, '#cdd6df');
  }

  /** The away end, which is further than anyone expected. */
  moon(c, Y, t) {
    const shirt = this.shirts[0], suit = '#eef2f6';
    oval(c, -260, Y(3100), W + 260, Y(2300), '#d9dde3');
    for (const [x, l, s] of [[150, 2950, 40], [700, 2930, 46], [880, 2890, 30], [300, 2830, 50], [620, 2800, 36], [760, 2690, 44], [260, 2640, 50]])
      oval(c, x - s * 1.6, Y(l) - s * .5, x + s * 1.6, Y(l) + s * .5, '#b9bfc8');
    for (const x of [330, 850]) line(c, [x, Y(3080), x, Y(3330)], suit, 5);
    box(c, 328, Y(3337), 852, Y(3253), WHITE);
    box(c, 332, Y(3333), 848, Y(3257), shirt);
    text(c, 'AWAY END', 590, Y(3295), 52, readable(shirt), 'center');
    for (const { start, people } of this.fans) {
      const hop = -abs(sin(t * 9 + start)) * 16;
      for (const [x, l, top, skin, arms] of people) {
        const y = Y(l) + hop;
        box(c, x - 14, y - 22, x + 14, y + 20, top);
        oval(c, x - 9, y - 40, x + 9, y - 20, skin);
        if (arms) for (const s of [-1, 1]) line(c, [x + s * 12, y - 18, x + s * 17, y - 46], skin, 5);
      }
    }
    // The fan who sends it back, in a space helmet.
    const X = 470, l = 3010;
    line(c, [X + 4, Y(l), X + 16, Y(l - 62)], suit, 17);
    const body = [X - 20, Y(l + 66), X + 20, Y(l + 66), X + 16, Y(l - 4), X - 16, Y(l - 4)];
    poly(c, body, shirt);
    line(c, [...body, body[0], body[1]], shirt, 8);
    for (const s of [-1, 1]) line(c, [X + s * 20, Y(l + 62), X + s * 52, Y(l + 34), X + s * 66, Y(l + 66)], suit, 12);
    oval(c, X - 26, Y(l + 122), X + 26, Y(l + 70), suit);
    oval(c, X - 19, Y(l + 112), X + 19, Y(l + 80), '#22303f');
  }
}
