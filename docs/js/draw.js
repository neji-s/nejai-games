// Colours and small canvas helpers shared by the scenes.

export const INK = '#0f1215', WHITE = '#ffffff';
export const SKINS = ['#f1c9a5', '#d9a47a', '#a86f45', '#6f4527'];
export const FONT = '"Avenir Next", "Helvetica Neue", "Segoe UI", Inter, Arial, sans-serif';
export const { sin, cos, abs, min, max, hypot, atan2, PI } = Math;

export const clamp = (v, low = 0, high = 1) => max(low, min(high, v));
export const smooth = s => (s = clamp(s), s * s * (3 - 2 * s));
export const range = n => Array.from({ length: n }, (_, i) => i);

const parts = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));

export function blend(a, b, amount) {
  const [p, q] = [parts(a), parts(b)];
  return '#' + p.map((v, i) => Math.round(v * (1 - amount) + q[i] * amount).toString(16).padStart(2, '0')).join('');
}

export const distance = (a, b) => parts(a).reduce((sum, v, i) => sum + abs(v - parts(b)[i]), 0);

/** White where it is clear enough on this colour, otherwise black. */
export function readable(colour) {
  const [r, g, b] = parts(colour).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
  return 1.05 / (.2126 * r + .7152 * g + .0722 * b + .05) >= 3.6 ? WHITE : INK;
}

/** Random choices. Give a seed to get the same ones every time. */
export function randomness(seed) {
  const next = seed === undefined ? Math.random : () => {
    seed = seed + 0x6d2b79f5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
  return {
    next,
    uniform: (a, b) => a + (b - a) * next(),
    whole: (a, b) => a + Math.floor(next() * (b - a)),
    choice: list => list[Math.floor(next() * list.length)],
  };
}

export function poly(c, points, colour) {
  if (points.length < 6) return;
  c.fillStyle = colour;
  c.beginPath();
  c.moveTo(points[0], points[1]);
  for (let i = 2; i < points.length; i += 2) c.lineTo(points[i], points[i + 1]);
  c.closePath();
  c.fill();
}

/** A closed shape with rounded corners, curving between the middles of its sides. */
export function blob(c, points, colour) {
  const n = points.length / 2, x = i => points[i % n * 2], y = i => points[i % n * 2 + 1];
  c.fillStyle = colour;
  c.beginPath();
  c.moveTo((x(0) + x(1)) / 2, (y(0) + y(1)) / 2);
  for (let i = 1; i <= n; i++) c.quadraticCurveTo(x(i), y(i), (x(i) + x(i + 1)) / 2, (y(i) + y(i + 1)) / 2);
  c.fill();
}

export function line(c, points, colour, width, cap = 'round') {
  if (points.length < 4) return;
  c.strokeStyle = colour;
  c.lineWidth = width;
  c.lineCap = cap;
  c.lineJoin = 'round';
  c.beginPath();
  c.moveTo(points[0], points[1]);
  for (let i = 2; i < points.length; i += 2) c.lineTo(points[i], points[i + 1]);
  c.stroke();
}

export function box(c, x, y, X, Y, colour) {
  c.fillStyle = colour;
  c.fillRect(x, y, X - x, Y - y);
}

export function oval(c, x, y, X, Y, colour) {
  c.fillStyle = colour;
  c.beginPath();
  c.ellipse((x + X) / 2, (y + Y) / 2, abs(X - x) / 2, abs(Y - y) / 2, 0, 0, 2 * PI);
  c.fill();
}

export function pill(c, x, y, w, h, colour) {
  c.fillStyle = colour;
  c.beginPath();
  c.moveTo(x + h / 2, y);
  c.arcTo(x + w, y, x + w, y + h, h / 2);
  c.arcTo(x + w, y + h, x, y + h, h / 2);
  c.arcTo(x, y + h, x, y, h / 2);
  c.arcTo(x, y, x + w, y, h / 2);
  c.fill();
}

/** Write a line of text, shrinking it if it would be wider than room. Returns its width. */
export function text(c, words, x, y, size, colour, align = 'left', room = 0, weight = 700) {
  c.font = `${weight} ${size}px ${FONT}`;
  let width = c.measureText(words).width;
  if (room && width > room) {
    size *= room / width;
    c.font = `${weight} ${size}px ${FONT}`;
    width = room;
  }
  c.fillStyle = colour;
  c.textAlign = align;
  c.textBaseline = 'middle';
  c.fillText(words, x, y + size * .04);
  return width;
}

/** How wide some text would be. */
export function measure(c, words, size, weight = 700) {
  c.font = `${weight} ${size}px ${FONT}`;
  return c.measureText(words).width;
}

/** Fit a canvas to its box on the page. Returns its size in CSS pixels. */
export function fit(canvas) {
  const w = canvas.clientWidth, h = canvas.clientHeight, dpr = min(2, window.devicePixelRatio || 1);
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  return [w, h, dpr];
}
