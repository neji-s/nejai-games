// The pages, input and the flow of a match.
import { INK, WHITE, readable, clamp, range, fit, box, randomness } from './draw.js';
import { Goal } from './goals.js';
import { Journey } from './journey.js';
import { Rules } from './rules.js';
import { Sound } from './sound.js';

const SECONDS = 20, ROUNDS = 5;
const CHOOSING = 5;  // Seconds you always get to pick a suggestion.
const MARKS = { 'Only the away end knows': '⭐', 'Puskas worthy': '🏆', 'Worldie': '⚡', 'Solid finish': '⚽', 'Tap-in': '✅' };
const NAMES = { daily: 'Daily', mixed: 'Mixed' };
const $ = id => document.getElementById(id);
const still = matchMedia('(prefers-reduced-motion: reduce)');
const slug = tier => tier ? tier.toLowerCase().replaceAll(' ', '-') : 'miss';

/** Storage that carries on without saving where the browser forbids it. */
const store = {
  get(key, other) {
    try { return JSON.parse(localStorage.getItem('away-days-' + key)) ?? other; } catch { return other; }
  },
  set(key, value) {
    try { localStorage.setItem('away-days-' + key, JSON.stringify(value)); } catch { /* Play on. */ }
  },
};

let rules, journey, goal, timer, page = 'loading', shown = 0;
const sound = new Sound();
const game = {
  mode: 'daily', timed: true, sound: store.get('sound', true), best: store.get('best', 0),
  schedule: [], score: 0, streak: 0, results: [],
};

const play = (name, offset) => { if (game.sound) sound.play(name, offset); };
/** Ignore presses for half a second after a page appears, so a double tap can't skip it. */
const settled = () => performance.now() - shown >= 500;

/** Make an element from a tag, its class and its contents. Text is never treated as HTML. */
function make(tag, name, ...inside) {
  const el = document.createElement(tag);
  if (name) el.className = name;
  el.append(...inside);
  return el;
}

function show(next) {
  journey?.stop();
  goal?.stop();
  journey = goal = null;
  clearInterval(timer);
  page = next;
  shown = performance.now();
  for (const el of document.querySelectorAll('main > section')) el.hidden = el.id !== next;
  $('mute').hidden = next === 'goal';
  scrollTo(0, 0);
}

// Home

const dailyResult = () => {
  const saved = store.get('daily');
  return saved?.number === rules.dailyNumber() && saved.results?.length === ROUNDS ? saved : null;
};

function home() {
  sound.stop();
  show('home');
  let heard = false;
  journey = new Journey($('journey'), {
    kits: rules.kits, scarves: rules.scarves,
    // The sound plays once a visit, so an idle home screen soon goes quiet.
    onLap() {
      if (heard || !game.sound || !sound.context) return;
      heard = true;
      play('journey', journey?.time);
    },
  });
  if (still.matches) {
    const picture = journey;
    const draw = () => { if (journey === picture) picture.draw(24, 0); };
    draw();
    addEventListener('resize', draw);
  } else journey.start();
  journey.listen = () => { if (!heard && !still.matches && game.sound) { heard = true; play('journey', journey.time); } };
  menu();
}

function menu() {
  const number = rules.dailyNumber(), played = dailyResult(), going = progress(), daily = game.mode === 'daily';
  for (const mode in NAMES) $(mode).setAttribute('aria-pressed', mode === game.mode);
  $('kick-off').textContent = !daily ? 'Kick off' : played ? "See today's result" : going ? `Resume match ${number}` : `Play match ${number}`;
  $('untimed').hidden = daily;
  $('note').textContent = (!daily ? 'Players, managers and the Big Six. 20 seconds a clue.'
    : played ? 'Come back tomorrow for five new clues.' : 'The same five clues for everyone today. One go.')
    + (!daily && game.best ? ` Your best is ${game.best} pts.` : '');
}

// A match

/** Today's match if it was left part way through. */
const progress = () => {
  const saved = store.get('progress');
  return saved?.number === rules.dailyNumber() && saved.results.length ? saved : null;
};

function kickOff() {
  if (game.mode !== 'daily') return start(true);
  const played = dailyResult();
  if (!played) return start(true);
  Object.assign(game, { score: played.score, results: played.results, number: played.number });
  finish(false);
}

function start(timed) {
  const daily = game.mode === 'daily', saved = daily && progress();
  Object.assign(game, { timed, score: 0, streak: 0, results: [], number: rules.dailyNumber() }, saved && { score: saved.score, streak: saved.streak, results: saved.results });
  game.schedule = daily ? rules.dailyMatch(game.number).slice(game.results.length) : rules.mixedMatch(store.get('seen', []));
  play('kick-off');
  advance();
}

function advance() {
  if (!game.schedule.length) return finish(true);
  const q = game.question = game.schedule.shift();
  if (game.mode !== 'daily') store.set('seen', [...store.get('seen', []).filter(id => id !== q.id), q.id]);
  show('quiz');
  hero(q);
  $('prompt').textContent = q.prompt;
  $('scope').textContent = `Premier League, 1992/93 to 2025/26. ${q.answers.length} possible answers.`;
  $('answer-box').value = '';
  game.asked = new Set();
  withdraw();
  $('answer-box').focus({ preventScroll: true });
  $('quiz').classList.toggle('timed', game.timed);
  if (!game.timed) return;
  game.hurried = false;
  // Clock time, so the countdown keeps going if the player leaves the page.
  game.end = Date.now() + SECONDS * 1000;
  tick();
  timer = setInterval(tick, 50);
}

function submit() {
  const raw = $('answer-box').value.trim(), q = game.question;
  if (page !== 'quiz' || !raw) return;
  if (game.offered.length && raw === game.typed) {
    // Enter picks the first suggestion, but not by a double press.
    if (performance.now() - game.offeredAt >= 500) choose(game.offered[0]);
    return;
  }
  withdraw();
  // The same spelling twice is an answer, not a typo.
  if (!game.asked.has(raw) && !rules.match(raw, q)) {
    const names = rules.suggest(raw, q.kind);
    if (names.length && !(game.timed && Date.now() >= game.end)) return offer(raw, names);
  }
  choose(raw);
}

/** Ask whether a misspelt answer was meant to be one of these names. */
function offer(raw, names) {
  Object.assign(game, { typed: raw, offered: names, offeredAt: performance.now() });
  if (game.timed && !game.asked.size && game.end - Date.now() < CHOOSING * 1000) {
    // A typo at the last second shouldn't cost the round. This happens once a clue.
    game.end = Date.now() + CHOOSING * 1000;
    game.hurried = false;
  }
  game.asked.add(raw);
  const button = (words, name, act) => {
    const el = make('button', name, words);
    el.type = 'button';
    el.addEventListener('click', act);
    return el;
  };
  $('names').replaceChildren(...names.map((n, i) => button(n, i ? '' : 'main', () => choose(n))),
    button('None of these', 'none', () => { withdraw(); $('answer-box').focus(); }));
  $('offer').hidden = false;
  $('hint').textContent = 'Pick a name, or change your answer and submit again.';
}

/** Take the suggestions away and let the player carry on typing. */
function withdraw() {
  game.offered = [];
  $('offer').hidden = true;
  $('hint').textContent = game.question.category === 'Clubs' ? 'Club name. One guess, so make it obscure.' : 'Full name or surname. One guess, so make it obscure.';
}

function tick() {
  const left = (game.end - Date.now()) / 1000;
  if (left <= 0) return choose(null);
  $('quiz').classList.toggle('hurry', left < 5);
  $('bar').style.transform = `scaleX(${left / SECONDS})`;
  $('clock').textContent = Math.ceil(left);
  if (left < 5 && !game.hurried) {
    game.hurried = true;
    play('countdown');
  }
}

const heading = () => [`Round ${game.results.length + 1} of ${ROUNDS}`, `${game.score} pts`, ...(game.streak ? [`${game.streak} in a row`] : [])].join('  ·  ');

/** Fill the top of the page with the colours of the club in the question. */
function hero(q) {
  const el = $('hero'), [main, trim] = q.club ? rules.kits[q.club] : [INK, WHITE], bars = make('div', q.club ? 'stripes' : 'scarves');
  el.style.background = main;
  el.style.color = q.club ? readable(main) : WHITE;
  if (q.club) bars.append(...range(3).map(() => make('i')));
  else bars.append(...rules.scarves.map(s => {
    const bar = make('i'), [a, b] = rules.kits[s];
    bar.style.background = `linear-gradient(90deg, ${a} 40%, ${b} 40% 60%, ${a} 60%)`;
    return bar;
  }));
  bars.style.setProperty('--trim', trim);
  el.replaceChildren(bars, make('p', 'top', heading()), make('p', 'subject', q.club || q.title), make('p', 'category', q.category));
}

function choose(raw) {
  if (page !== 'quiz') return;
  if (game.timed && Date.now() >= game.end) raw = null;
  const q = game.question, found = raw ? rules.match(raw, q) : null, worth = found ? found.points : 0;
  game.streak = found ? game.streak + 1 : 0;
  const bonus = game.streak === 3 ? 30 : 0;
  if (bonus) game.streak = 0;
  game.score += worth + bonus;
  const reply = found ? found.name : raw || (raw === null ? 'Time expired' : 'Passed'), tier = found ? rules.tier(worth) : null;
  game.results.push([q.club || q.title, reply, worth + bonus, worth]);
  Object.assign(game, { found, reply, worth, bonus, tier, tried: Boolean(raw) });
  if (game.mode === 'daily') {
    const { number, score, streak, results } = game;
    store.set(results.length === ROUNDS ? 'daily' : 'progress', { number, score, streak, results });
  }
  game.cheer = bonus ? 'hat-trick' : found ? 'goal-' + slug(tier) : raw ? 'miss' : 'groan';
  $('answer-box').blur();
  if (!raw || still.matches) return answer();
  // Points are settled by now. The goal only shows them.
  show('goal');
  play('build-' + slug(tier));
  const club = q.club || rules.scarves[Math.floor(Math.random() * rules.scarves.length)];
  goal = new Goal($('pitch'), {
    points: worth, tier, colour: tier && rules.colour(tier), shirts: rules.kits[club], kits: rules.kits, scarves: rules.scarves, land, done: answer,
  });
}

/** React to the shot, once. */
function land() {
  if (game.cheer) play(game.cheer);
  game.cheer = null;
}

function count(el, total, before = '') {
  if (still.matches) return void (el.textContent = before + total);
  const begin = performance.now();
  const step = now => {
    const s = clamp((now - begin) / 700);
    el.textContent = before + Math.round(total * (1 - (1 - s) ** 3));
    if (s < 1 && el.isConnected) requestAnimationFrame(step);
  };
  step(begin);
}

function answer() {
  // The goal may have been skipped before the ball went in.
  land();
  show('answer');
  const { question: q, found, reply, worth, bonus, tier, tried } = game;
  $('verdict').classList.toggle('scored', Boolean(found));
  $('so-far').textContent = [`Round ${game.results.length} of ${ROUNDS}`, `${game.score} pts`, ...(game.streak ? [`${game.streak} in a row`] : [])].join('  ·  ');
  $('result').textContent = found ? tier + (bonus ? '. Hat-trick! 30 bonus points' : '') : tried ? 'Off target' : 'No points';
  $('reply').textContent = reply;
  $('detail').textContent = found ? found.detail : '';
  count($('gain'), worth + bonus, '+');
  $('asked').textContent = q.prompt;
  const best = q.answers.map(a => [a, Math.random()]).sort((a, b) => b[0].points - a[0].points || a[1] - b[1]).slice(0, 3).map(([a]) => a);
  $('best').replaceChildren(...best.map(a => make('li', '', make('b', '', a.name), make('span', '', a.detail), make('b', 'pts', `${a.points} pts`))));
  $('next').textContent = game.schedule.length ? 'Next round' : 'See result';
  if (bonus) burst();
}

function finish(fresh) {
  show('finish');
  fresh ? play('full-time') : sound.stop();
  const daily = game.mode === 'daily', wins = game.results.filter(r => r[2] > 0).length, record = !daily && game.score > game.best;
  if (record) store.set('best', game.best = game.score);
  $('whistle').textContent = daily ? `Match ${game.number}, full time` : 'Full time';
  count($('total'), game.score);
  $('summary').textContent = ['points', wins === ROUNDS ? 'Perfect game' : `${wins} of ${ROUNDS} correct`,
    daily ? 'New clues tomorrow' : record ? 'New personal best' : `Personal best ${game.best}`].join('  ·  ');
  $('rounds').replaceChildren(...game.results.map(([clue, reply, gain, worth]) =>
    make('li', gain ? 'scored' : '', make('b', '', reply), make('span', '', clue), make('span', 'tier', gain ? rules.tier(worth) : 'No points'), make('b', 'pts', `+${gain}`))));
  $('again').hidden = daily;
  $('share').textContent = 'Share result';
  $('share').classList.toggle('main', daily);
  if (fresh && wins === ROUNDS) burst();
}

function shareText() {
  const marks = game.results.map(([, , gain, worth]) => gain ? MARKS[rules.tier(worth)] : '❌').join('');
  const best = Math.max(0, ...game.results.map(r => r[2] ? r[3] : 0));
  const name = game.mode === 'daily' ? `Away Days #${game.number}` : 'Away Days, mixed';
  return `${name}: ${game.score} pts\n${marks}\n${best ? `Best: ${rules.tier(best)}\n` : ''}Can you beat me?\n${location.origin}${location.pathname}`;
}

async function share() {
  const text = shareText();
  // Phones open the share sheet. Computers copy.
  if (navigator.share && matchMedia('(pointer: coarse)').matches) {
    try { return await navigator.share({ text }); } catch (error) { if (error.name === 'AbortError') return; }
  }
  try {
    await navigator.clipboard.writeText(text);
    $('share').textContent = 'Copied';
  } catch {
    prompt('Copy your result:', text);
  }
}

/** Confetti over whichever page is showing. */
function burst() {
  if (still.matches) return;
  const canvas = $('confetti'), c = canvas.getContext('2d'), rng = randomness(), begin = performance.now();
  canvas.hidden = false;
  const bits = range(90).map(() => [rng.next(), rng.uniform(-.25, .25), rng.uniform(-.9, -.2), rng.uniform(3, 7), rng.choice(Object.values(rules.kits).flat())]);
  const step = now => {
    const t = (now - begin) / 1000, [w, h, dpr] = fit(canvas);
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, w, h);
    for (const [x, vx, vy, r, colour] of bits) {
      const X = (x + vx * t) * w, Y = (.35 + vy * t + t * t * .8) * h;
      box(c, X - r, Y - r, X + r, Y + r * .6, colour);
    }
    if (t < 2.4) requestAnimationFrame(step);
    else canvas.hidden = true;
  };
  requestAnimationFrame(step);
}

// Input

function status() {
  $('mute').textContent = game.sound ? 'Sound on' : 'Sound off';
  $('mute').setAttribute('aria-pressed', game.sound);
}

function listen() {
  const guarded = (id, act) => $(id).addEventListener('click', () => settled() && act());
  const skip = () => { if (page === 'goal' && settled()) answer(); };
  for (const mode in NAMES) $(mode).addEventListener('click', () => { game.mode = mode; menu(); });
  guarded('kick-off', kickOff);
  guarded('untimed', () => start(false));
  guarded('next', advance);
  guarded('again', () => start(game.timed));
  guarded('menu', home);
  guarded('share', share);
  $('goal').addEventListener('click', skip);
  $('pass').addEventListener('click', () => choose(''));
  $('guess').addEventListener('submit', event => {
    event.preventDefault();
    submit();
  });
  $('mute').addEventListener('click', () => {
    store.set('sound', game.sound = !game.sound);
    if (!game.sound) sound.stop();
    status();
  });
  addEventListener('keydown', event => {
    if (event.key !== 'Enter' || event.repeat || event.target.closest?.('button, input, a')) return;
    event.preventDefault();
    if (page === 'home') kickOff();
    else if (page === 'goal') skip();
    else if (page === 'answer' && settled()) advance();
    else if (page === 'finish' && settled()) game.mode === 'daily' ? home() : start(game.timed);
  });
  // The first tap anywhere lets the browser play sound. Join the journey where it has got to,
  // unless that tap was on a button that is about to play something else.
  const wake = event => {
    if (!sound.unlock()) return;
    if (page === 'home' && !event.target.closest?.('#kick-off, #untimed, #mute') && event.key !== 'Enter') journey?.listen();
  };
  for (const kind of ['pointerup', 'keydown']) addEventListener(kind, wake, true);
  document.addEventListener('visibilitychange', () => { if (document.hidden) sound.stop(); });
}

async function begin() {
  try {
    const reply = await fetch('data.json');
    if (!reply.ok) throw new Error(reply.statusText);
    rules = new Rules(await reply.json());
  } catch {
    $('loading').querySelector('p').textContent = "The clues didn't load. Check your connection and refresh the page.";
    return;
  }
  sound.load(['journey', 'kick-off', 'countdown', 'groan', 'miss', 'build-miss', 'hat-trick', 'full-time',
    ...Object.keys(MARKS).flatMap(tier => ['build-' + slug(tier), 'goal-' + slug(tier)])]);
  status();
  listen();
  home();
}

begin();
