// Matching answers, points and drawing questions. Matches awaydays/rules.py, which exports the data.

const ODD = { 'ø': 'o', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'æ': 'ae', 'ı': 'i' };

/** Reduce a name to its letters and numbers, so accents, spaces and capitals don't matter. */
export const clean = s => s.toLowerCase().replace(/ß/g, 'ss').replace(/[øłđðæı]/g, ch => ODD[ch])
  .normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '');

/** Which letters a key uses, as bits. Comparing these is a quick way to rule names out. */
const letters = key => [...key].reduce((bits, ch) => bits | 1 << ch.codePointAt(0) % 32, 0);
const bitCount = n => { let c = 0; for (; n; n &= n - 1) c++; return c; };
const less = (a, b) => a < b ? -1 : a > b ? 1 : 0;

/** Count the letters added, missed, changed or swapped between two keys, giving up beyond most. */
function slips(a, b, most) {
  let older = [], old = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const now = [i];
    let low = i;
    for (let j = 1; j <= b.length; j++) {
      let cost = Math.min(old[j] + 1, now[j - 1] + 1, old[j - 1] + (a[i - 1] !== b[j - 1]));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) cost = Math.min(cost, older[j - 2] + 1);
      now.push(cost);
      low = Math.min(low, cost);
    }
    if (low > most) return most + 1;
    [older, old] = [old, now];
  }
  return old[b.length];
}

/** Each way to shorten a full name to a surname. */
const endings = n => n.split(/\s+/).map((_, i, words) => i ? clean(words.slice(i).join('')) : '').filter(Boolean);

export class Rules {
  constructor(data) {
    Object.assign(this, data);
    this.scores = {};
    for (const [kind, list] of Object.entries(data.names)) this.scores[kind] = new Map(list.map(([n, p]) => [clean(n), p]));
    this.questions = data.questions.map(([category, prompt, title, club, kind, who, what], id) => ({
      id, category, prompt, title, club, kind,
      answers: who.map((n, i) => ({ name: data.names[kind][n][0], points: data.names[kind][n][1], detail: data.details[what[i]] })),
    }));
    const [y, m, d] = data.firstDaily.split('-');
    this.first = Date.UTC(y, m - 1, d);
  }

  tier(points) { return this.tiers.find(([least]) => points >= least)[1]; }
  colour(tier) { return this.tiers.find(([, name]) => name === tier)[2]; }

  /** Clean a name after replacing a short first name, so Matt and Matthew agree. */
  familiar(s) {
    const [first, ...rest] = s.trim().split(' '), key = clean(first), last = clean(rest.join(' '));
    return last ? `${this.same[key] || key} ${last}` : '';
  }

  /** The answer someone means, or null. */
  match(s, { answers, kind }) {
    const key = clean(s);
    if (!key) return null;
    const alias = Object.hasOwn(this.aliases, key) ? this.aliases[key] : null, person = clean(alias || key);
    const exact = answers.find(a => clean(a.name) === key);
    if (exact) return exact;
    if (kind === 'club') {
      const short = key.endsWith('fc') ? this.aliases[key.slice(0, -2)] : null;
      return answers.find(a => a.name === alias || a.name === short) || null;
    }
    // Only relax the first name if this is not already another player's exact name.
    const nickname = this.scores[kind].has(key) ? '' : this.familiar(s);
    const found = answers.filter(a => clean(a.name) === person || endings(a.name).includes(key) || (nickname && nickname === this.familiar(a.name)));
    // A surname can fit several answers. Award the least famous.
    return found.reduce((best, a) => !best || a.points > best.points ? a : best, null);
  }

  /**
   * Every way to spell each known name, as [key, letters, name to suggest, points]. The second list
   * ignores differences such as Matt and Matthew. Names come from the whole game rather than one
   * question, so a suggestion never hints at whether an answer is right.
   */
  spellings(kind) {
    this.spelt ??= {};
    if (this.spelt[kind]) return this.spelt[kind];
    const full = new Map(), last = new Map(), scores = this.scores[kind], club = kind === 'club';
    for (const [n] of this.names[kind]) {
      const key = clean(n);
      if (!full.has(key) || n < full.get(key)) full.set(key, n);
    }
    for (const [key, n] of full) {
      const words = n.split(/\s+/);
      for (let i = 1; i < words.length && !club; i++) {
        const end = clean(words.slice(i).join(''));
        if (!last.has(end)) last.set(end, new Map());
        last.get(end).set(key, words.slice(i).join(' '));
      }
    }
    const plain = new Map([...full].map(([key, n]) => [key, [n, scores.get(key)]]));
    for (const [key, owners] of last) {
      // A shared surname is suggested on its own, since the player didn't say which one they meant.
      const name = owners.size > 1 ? [...owners.values()].sort(less)[0] : full.get(owners.keys().next().value);
      if (!plain.has(key)) plain.set(key, [name, Math.min(...[...owners.keys()].map(o => scores.get(o)))]);
    }
    for (const [key, n] of Object.entries(this.aliases)) {
      const person = clean(n);
      if (full.has(person) && !plain.has(key)) plain.set(key, [full.get(person), scores.get(person)]);
    }
    const nicknames = club ? [] : [...full].map(([key, n]) => [this.familiar(n), n, scores.get(key)]).filter(([key]) => key);
    return this.spelt[kind] = [[...plain].map(([key, [n, p]]) => [key, letters(key), n, p]), nicknames.map(([key, n, p]) => [key, letters(key), n, p])];
  }

  /** Up to three names someone may have misspelt. A name that exists has no suggestions. */
  suggest(s, kind) {
    // A first name alone isn't an answer, but it isn't a typo either.
    this.known ??= new Set([...Object.keys(this.names).flatMap(k => this.spellings(k).flat().map(([key]) => key)),
      ...[...this.names.player, ...this.names.manager].map(([n]) => clean(n.split(/\s+/)[0]))]);
    const typed = [clean(s), this.familiar(s)];
    if (typed[0].length < 4 || typed.some(key => this.known.has(key))) return [];
    const best = new Map(), order = (a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2] || less(a[3], b[3]);
    this.spellings(kind).forEach((group, i) => {
      const key = typed[i];
      if (!key) return;
      const most = key.length < 5 ? 1 : key.length < 11 ? 2 : 3, mine = letters(key);
      for (const [other, theirs, n, p] of group) {
        if (Math.abs(other.length - key.length) > most || bitCount(mine & ~theirs) > most || bitCount(theirs & ~mine) > most) continue;
        const gap = slips(key, other, most);
        // Two slips in a short name are only believable if it starts the same way.
        if (gap > most || gap >= other.length / 2 || (gap > 1 && key.length < 6 && key[0] !== other[0])) continue;
        // Closest first, then those that start the same way, then the best known.
        const rank = [gap, Number(key[0] !== other[0]), p, n];
        if (!best.has(n) || order(rank, best.get(n)) < 0) best.set(n, rank);
      }
    });
    const ranked = [...best.values()].sort(order);
    return ranked.filter(([gap]) => gap <= ranked[0][0] + 1).slice(0, 3).map(r => r[3]);
  }

  /** Today's match number, by the date where the player is. */
  dailyNumber(now = new Date()) {
    return Math.max(1, Math.round((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - this.first) / 864e5) + 1);
  }

  dailyMatch(number) { return this.daily[(number - 1) % this.daily.length].map(i => this.questions[i]); }

  /** Five different kinds of question, avoiding repeated clubs and those asked recently. */
  mixedMatch(seen) {
    const rank = new Map(seen.map((id, i) => [id, i])), kinds = Object.entries(this.weights), out = [], worn = new Set();
    const pick = list => list[Math.floor(Math.random() * list.length)];
    while (out.length < 5) {
      const chosen = new Set(out.map(q => q.category));
      const category = pick(kinds.filter(([k]) => !chosen.has(k)).flatMap(([k, n]) => Array(n).fill(k)));
      const all = this.questions.filter(q => q.category === category), age = q => rank.get(q.id) ?? -1;
      let fresh = all.filter(q => !q.club || !worn.has(q.club));
      if (!fresh.length) fresh = all;
      const oldest = Math.min(...fresh.map(age)), q = pick(fresh.filter(q => age(q) === oldest));
      out.push(q);
      if (q.club) worn.add(q.club);
    }
    return out;
  }
}
