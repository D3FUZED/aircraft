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

/** First how long the text is, in four bytes, then the text, and then the numbers. The text is the file without them, and for each row of them where it belongs, how long it is, and how it was sorted. */
export function unpack(all) {
  const end = 4 + new DataView(all.buffer, all.byteOffset).getUint32(0, true), { file, rows } = JSON.parse(new TextDecoder().decode(all.subarray(4, end))); let at = end;
  for (const [path, length, size, step, change] of rows) { const last = path.pop(); path.reduce((o, k) => o[k], file)[last] = sorted(all.subarray(at, at += length), size, step, change); }
  return file;
}
/**
 * An entry of a row has `size` bytes, such as the place, the direction and the colour of a point, in numbers of `step` bytes. They come sorted: the first number of every entry, then the second of every entry, and so on.
 * With `change` each of them is how much it differs from the one before, with the sign in the lowest bit.
 */
function sorted(b, size, step, change) {
  const n = b.length, out = new Uint8Array(n); if (!size) { out.set(b); return out; }
  for (let p = 0, k = 0; p < size; p += step) {
    let v = 0;
    for (let i = p; i < n; i += size, k += step) {
      let x = b[k]; for (let j = 1; j < step; j++) x |= b[k + j] << 8 * j;
      if (change) x = v = v + (x >>> 1 ^ -(x & 1)) | 0;
      for (let j = 0; j < step; j++) out[i + j] = x >> 8 * j;
    }
  }
  return out;
}
