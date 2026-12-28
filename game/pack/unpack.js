// The shapes of the game are long rows of numbers, written as text inside .json files, because that works on every page.
// The website sends the same numbers in a form that gets much smaller on the way (tools/shapes.ts writes it), and `load` puts them back exactly as they were. Fetch every file with such numbers with it, and read them with `bytes` or `points`.
const PACKED = typeof __PACKED__ !== 'undefined' && __PACKED__;

/** Numbers out of a file from `load`, in a buffer of their own. */
export const bytes = x => { if (typeof x !== 'string') return x; const t = atob(x), b = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); return b; };
/** The same for the points of a shape, `size` bytes each, which meshoptimizer has made smaller. The website has them as they are, because then they get smaller still. */
export const points = (x, n, size, decoder) => { if (typeof x !== 'string') return x; const b = new Uint8Array(n * size); decoder.decodeVertexBuffer(b, n, size, bytes(x)); return b; };

/** A .json file, with its long rows of numbers as text or already as bytes. */
export async function load(url) {
  const r = await fetch(PACKED ? url.replace(/\.json$/, '.bin') : url); if (r.ok === false) throw new Error(`${url}: ${r.status}`);
  return PACKED ? unpack(new Uint8Array(await r.arrayBuffer())) : r.json();
}

/**
 * First how long the text is, in four bytes, then the text, and then the numbers. The text is the file without them, and for each row of them where it belongs, how long it is, and how it was sorted.
 * The rows are called `later` in a file with lists or corners of triangles in steps. A page that was open before the website sent those finds no `rows` and says that it could not load the airport, where it would have drawn broken land.
 */
export function unpack(all) {
  const end = 4 + new DataView(all.buffer, all.byteOffset).getUint32(0, true), { file, rows, later = rows, lists } = JSON.parse(new TextDecoder().decode(all.subarray(4, end))); let at = end;
  if (lists) {
    /** So many whole numbers of `size` bytes: first the lowest byte of each, then the next one of each. */
    const whole = (n, size) => { const out = new Int32Array(n); for (let j = 0; j < size; j++) for (let i = 0; i < n; i++) out[i] |= all[at++] << 8 * j; return out; };
    const next = lists.map(([deep, ...how]) => numbers(deep, how, whole));
    const fill = o => { for (const k in o) { const x = o[k]; if (typeof x === 'string') { if (x[0] === '~') o[k] = next[x.slice(1)](); } else if (x && typeof x === 'object') fill(x); } }; fill(file);
  }
  for (const [path, length, size, step, change] of later) { const last = path.pop(); path.reduce((o, k) => o[k], file)[last] = sorted(all.subarray(at, at += length), size, step, change); }
  return file;
}
/**
 * An entry of a row has `size` bytes, such as the place, the direction and the colour of a point, in numbers of `step` bytes. They come sorted: the first number of every entry, then the second of every entry, and so on.
 * With `change` each of them is how much it differs from the one before, with the sign in the lowest bit. With `change` 2 they are the corners of triangles, and each says how far back from the newest corner it lies.
 */
function sorted(b, size, step, change) {
  const n = b.length, out = new Uint8Array(n); if (!size) { out.set(b); return out; }
  for (let p = 0, k = 0; p < size; p += step) {
    let v = 0;
    for (let i = p; i < n; i += size, k += step) {
      let x = b[k]; for (let j = 1; j < step; j++) x |= b[k + j] << 8 * j;
      if (change === 2) { x = v - x & (step < 4 ? 65535 : -1); if (x === v) v++; } else if (change) x = v = v + (x >>> 1 ^ -(x & 1)) | 0;
      for (let j = 0; j < step; j++) out[i + j] = x >> 8 * j;
    }
  }
  return out;
}
/**
 * Lists of numbers that are text in the file, such as every outline of one kind of paving: [[[x, y, x, y, …], …], …], `deep` lists in each other. "~3" stands where one of the fourth kind belongs, and they come in the order in which they stand in the file.
 * First how long every list is, then all numbers as steps from the one that stood `back` before, in hundredths if `digits` is 2. The few that have more digits, `most`, come last: how far on from the one before, and what they are more.
 */
function numbers(deep, [back, digits, most, longs, longSize, n, size, few, fewSize, moreSize], whole) {
  const long = whole(longs, longSize), v = whole(n, size), one = 10 ** digits, fine = 10 ** (most - digits), sign = x => x >>> 1 ^ -(x & 1); let l = 0, k = 0;
  for (let i = 0; i < n; i++) v[i] = sign(v[i]) + (i < back || !back ? 0 : v[i - back]);
  const out = most ? new Float64Array(n) : v; if (most) for (let i = 0; i < n; i++) out[i] = v[i] / one;
  const on = whole(few, fewSize), more = whole(few, moreSize); for (let j = 0, i = 0; j < few; j++) { i += on[j]; out[i] = (v[i] * fine + sign(more[j])) / 10 ** most; }
  // Lists of numbers are made apart from lists of lists, or the browser puts every number into a box of its own, which takes three times the memory.
  const last = n => { const a = new Array(n); for (let i = 0; i < n; i++) a[i] = out[k++]; return a; }, take = d => { const n = long[l++]; if (d < 2) return last(n); const a = new Array(n); for (let i = 0; i < n; i++) a[i] = take(d - 1); return a; };
  return () => take(deep);
}
