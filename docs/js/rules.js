// Matching answers, points and drawing questions. Matches awaydays/rules.py, which exports the data.

const ODD = { 'ø': 'o', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'æ': 'ae', 'ı': 'i' };

/** Reduce a name to its letters and numbers, so accents, spaces and capitals don't matter. */
export const clean = s => s.toLowerCase().replace(/ß/g, 'ss').replace(/[øłđðæı]/g, ch => ODD[ch])
  .normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '');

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
