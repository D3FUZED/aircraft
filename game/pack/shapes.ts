// Writes the files with shapes for the website. In the .json files their numbers are text, which every page can read, but which takes a third more on the way and hides from the compression what is alike.
// Here they become bytes again, sorted so that what is alike stands together. assets/pack/pack.js puts them back exactly.
import { brotliCompressSync, constants, inflateRawSync } from 'node:zlib';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

/** How a row of numbers is sorted: bytes of one entry, bytes of one number, and whether only the changes are written down (2: how far back from the newest corner each corner of a triangle lies). No size: as it is. */
export type Way = readonly [size: number, step: 1 | 2 | 4, change: 0 | 1 | 2];
const PLAIN: Way = [0, 1, 0];

/** The other direction of `sorted` in assets/pack/pack.js. */
export function sort(b: Uint8Array, [size, step, change]: Way): Uint8Array {
  if (!size) return b;
  const n = b.length, out = new Uint8Array(n), bits = 32 - 8 * step;
  for (let p = 0, k = 0; p < size; p += step) {
    let v = 0;
    for (let i = p; i < n; i += size, k += step) {
      let x = 0; for (let j = 0; j < step; j++) x |= b[i + j]! << 8 * j;
      if (change === 2) { x = v - x; if (!x) v++; } else if (change) { const d = (x - v) << bits >> bits; v = x; x = d << 1 ^ d >> 31; }
      for (let j = 0; j < step; j++) out[k + j] = x >> 8 * j;
    }
  }
  return out;
}

/** What is tried for a row of which nobody says what is in it. */
const WAYS: readonly Way[] = ([[2, 1], [2, 2], [3, 1], [4, 1], [4, 2], [6, 2], [8, 2], [10, 2], [12, 2]] as const).flatMap(([size, step]): Way[] => [[size, step, 0], [size, step, 1]]);
/** The way in which these get smallest. The website is packed better than this tries, so a way has to be clearly better than none. */
export function best(b: Uint8Array): Way {
  const small = (w: Way): number => brotliCompressSync(sort(b, w), { params: { [constants.BROTLI_PARAM_QUALITY]: 9 } }).length; let way = PLAIN, least = small(PLAIN) * 0.97;
  for (const w of WAYS) if (b.length % w[0] === 0) { const n = small(w); if (n < least) { least = n; way = w; } }
  return way;
}

/** Lists of numbers that are text in the file, all those of one name and as many lists in each other: how long each list is, and their numbers. */
interface Lists { deep: number; long: number[]; all: number[]; text: string[] }
const STANDS = '~', FEW = 64, DIGITS = 6;
/** How many lists are in each other down to the numbers, the same everywhere. 0 if it is something else. */
function deepOf(o: unknown): number {
  if (!Array.isArray(o) || !o.length) return 0;
  if (o.every((x) => typeof x === 'number')) return o.every((x) => digitsOf(x) <= DIGITS) ? 1 : 0;
  const deep = deepOf(o[0]); return deep && o.every((x) => deepOf(x) === deep) ? deep + 1 : 0;
}
/** How many digits a number has behind the point. Dividing a whole number by this gives exactly what the text says. */
function digitsOf(x: number): number { for (let d = 0; d <= DIGITS; d++) { const n = Math.round(x * 10 ** d); if (Math.abs(n) < 2 ** 29 && n / 10 ** d === x) return d; } return Infinity; }
/** Whole numbers from 0, the lowest byte of each first. `size`: bytes that the largest needs. */
function whole(v: Int32Array): [size: number, bytes: Uint8Array] {
  const most = v.reduce((m, x) => Math.max(m, x >>> 0), 0), size = most < 2 ** 8 ? 1 : most < 2 ** 16 ? 2 : most < 2 ** 24 ? 3 : 4, n = v.length, out = new Uint8Array(n * size);
  for (let j = 0; j < size; j++) for (let i = 0; i < n; i++) out[j * n + i] = v[i]! >>> 8 * j;
  return [size, out];
}
const sign = (d: number): number => d << 1 ^ d >> 31;
const small = (b: Uint8Array | string): number => brotliCompressSync(b, { params: { [constants.BROTLI_PARAM_QUALITY]: 9 } }).length;
/** The other direction of `numbers` in assets/pack/pack.js: what it has to know, and the bytes. Null when the text is as small. */
function packed({ deep, long, all, text }: Lists): [number[], Uint8Array] | null {
  // Most outlines are written in centimetres. A few places with a digit more would make all the others longer, so they come apart.
  const digits = all.map(digitsOf), most = digits.reduce((a, b) => Math.max(a, b), 0); let usual = 0; while (digits.filter((d) => d > usual).length > all.length * 0.05) usual++;
  const v = Int32Array.from(all, (x) => Math.round(x * 10 ** usual)), fine = 10 ** (most - usual), odd = digits.flatMap((d, i) => (d > usual ? [i] : []));
  let least = Infinity, best: [number, number, Uint8Array] | null = null;
  for (const back of [0, 1, 2, 3]) { const [size, b] = whole(v.map((x, i) => sign(x - (back && i >= back ? v[i - back]! : 0)))), n = small(b); if (n < least) { least = n; best = [back, size, b]; } }
  const [back, size, b] = best!, [longSize, l] = whole(Int32Array.from(long)), [fewSize, on] = whole(Int32Array.from(odd, (i, k) => i - (odd[k - 1] ?? 0))), [moreSize, more] = whole(Int32Array.from(odd, (i) => sign(Math.round(all[i]! * 10 ** most) - v[i]! * fine)));
  const bytes = Buffer.concat([l, b, on, more]); return small(bytes) < small(text.join()) * 0.97 ? [[deep, back, usual, most, long.length, longSize, all.length, size, odd.length, fewSize, moreSize], bytes] : null;
}
/** Takes the lists of numbers out of a file, with "~0" and so on where they were. */
function lists(file: unknown): { how: number[][]; bytes: Uint8Array[] } {
  const found = new Map<string, Lists & { at: [o: Record<string, unknown>, k: string][] }>(), how: number[][] = [], bytes: Uint8Array[] = []; let none = false;
  const walk = (o: Record<string, unknown>, name: string): void => { for (const k of Object.keys(o)) {
    const x = o[k], own = /^\d*$/.test(k) ? name : k, deep = deepOf(x); if (typeof x === 'string' && x.startsWith(STANDS)) none = true;
    if (!deep) { if (x && typeof x === 'object') walk(x as Record<string, unknown>, own); continue; }
    const key = `${own} ${deep}`, l = found.get(key) ?? { deep, long: [], all: [], text: [], at: [] }; found.set(key, l); l.at.push([o, k]); l.text.push(JSON.stringify(x));
    const down = (a: unknown[], d: number): void => { l.long.push(a.length); for (const y of a) if (d > 1) down(y as unknown[], d - 1); else l.all.push(y as number); }; down(x as unknown[], deep);
  } }; walk({ file }, '');
  if (!none) for (const l of found.values()) { const p = l.all.length > FEW && packed(l); if (!p) continue; for (const [o, k] of l.at) o[k] = STANDS + how.length; how.push(p[0]); bytes.push(p[1]); }
  return { how, bytes };
}

type Row = readonly [path: (string | number)[], numbers: Uint8Array, way: Way];
interface Shape { bones?: string[]; lods?: Shape[]; verts?: number; vb?: string; v?: string; nv?: number; stride?: number; glb?: string; bin?: string; kinds?: Record<string, { vb?: string; points?: number }> }
const from = (text: string): Uint8Array => new Uint8Array(Buffer.from(text, 'base64'));
/** The points as they are: meshoptimizer's own packing is for reading fast, and hides more than it saves. */
const loose = (b: Uint8Array, n: number, size: number): Uint8Array => { const out = new Uint8Array(n * size); MeshoptDecoder.decodeVertexBuffer(out, n, size, b); return out; };

/** The same for a model of an aircraft. Its lists of triangles stay packed, because those do get smaller that way. */
export function looseModel(glb: Uint8Array): Uint8Array {
  interface View { buffer: number; byteOffset?: number; byteLength: number; byteStride?: number; extensions?: Record<string, { buffer: number; byteOffset?: number; byteLength: number; byteStride: number; count: number; mode: string; filter?: string }> }
  const PACK = 'EXT_meshopt_compression', b = Buffer.from(glb.buffer, glb.byteOffset, glb.length), long = b.readUInt32LE(12), file = JSON.parse(b.toString('utf8', 20, 20 + long)) as { buffers: { byteLength: number }[]; bufferViews: View[] }, all = b.subarray(28 + long), parts: Uint8Array[] = []; let at = 0;
  const put = (p: Uint8Array): number => { const was = at; parts.push(p); at += p.length; if (at % 4) { const gap = 4 - at % 4; parts.push(new Uint8Array(gap)); at += gap; } return was; };
  for (const v of file.bufferViews) {
    const x = v.extensions?.[PACK], { byteOffset = 0, byteLength } = x ?? v, here = all.subarray(byteOffset, byteOffset + byteLength);
    if (x?.mode !== 'ATTRIBUTES' || (x.filter && x.filter !== 'NONE')) { (x ?? v).byteOffset = put(here); continue; }
    delete v.extensions; v.buffer = x.buffer; v.byteOffset = put(loose(here, x.count, x.byteStride));
  }
  file.buffers[0]!.byteLength = at;
  const words = Buffer.from(JSON.stringify(file)), text = Buffer.concat([words, Buffer.alloc((4 - words.length % 4) % 4, ' ')]), head = Buffer.alloc(20), next = Buffer.alloc(8);
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + text.length + at, 8); head.writeUInt32LE(text.length, 12); head.write('JSON', 16); next.writeUInt32LE(at, 0); next.write('BIN\0', 4);
  return new Uint8Array(Buffer.concat([head, text, next, ...parts]));
}

/** Every row of numbers in a file that is long enough to matter, and where it is. */
function rowsOf(o: unknown, path: (string | number)[] = []): [path: (string | number)[], text: string][] {
  if (typeof o === 'string') return o.length > 200 && o.length % 4 === 0 && /^[A-Za-z0-9+/]+=*$/.test(o) ? [[path, o]] : [];
  if (Array.isArray(o)) return o.flatMap((x, i) => rowsOf(x, [...path, i]));
  return o && typeof o === 'object' ? Object.entries(o).flatMap(([k, x]) => rowsOf(x, [...path, k])) : [];
}
type Corners = Uint16Array<ArrayBuffer> | Uint32Array<ArrayBuffer>;
/** The same triangles in an order in which each touches the one before, where it can, and the corners in the order in which they are needed: that takes a fraction of what it takes to say which corners they have in any order. `place`: where each corner goes. */
function follow(was: Corners, n: number): { now: Corners; place: Int32Array } {
  const now = was.slice(), edges = new Map<number, number>(), done = new Uint8Array(was.length), place = new Int32Array(n).fill(-1); let at = 0, next = 0;
  /** The corner that comes `on` after another one in its triangle. */
  const corner = (c: number, on: number): number => was[c - c % 3 + (c + on) % 3]!;
  for (let c = 0; c < was.length; c++) edges.set(corner(c, 0) * n + corner(c, 1), c);
  for (let first = 0; first < was.length; first += 3) for (const todo = [first]; todo.length;) {
    const c = todo.pop()!; if (done[c - c % 3]) continue; done[c - c % 3] = 1;
    for (const on of [0, 1, 2]) { const v = corner(c, on); if (place[v]! < 0) place[v] = next++; now[at++] = place[v]!; }
    for (const on of [0, 2, 1]) { const e = edges.get(corner(c, on + 1) * n + corner(c, on)); if (e !== undefined) todo.push(e); }
  }
  // Corners without a triangle.
  for (let v = 0; v < n; v++) if (place[v]! < 0) place[v] = next++;
  return { now, place };
}
const text = (a: Corners | Int16Array): string => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
const list = (s: string, n: number): Corners => { const { buffer } = new Uint8Array(from(s)); return n > 65535 ? new Uint32Array(buffer) : new Uint16Array(buffer); };
/** `parts` numbers for each corner, those of one corner side by side. */
function moved(a: Int16Array, place: Int32Array, parts: number): Int16Array { const out = a.slice(); for (const [v, p] of place.entries()) for (let k = 0; k < parts; k++) out[p * parts + k] = a[v * parts + k]!; return out; }

interface Land { n?: number; t?: number; xy?: string; z?: string; i?: string }
/** The land: places, heights and triangles as they are. */
function landInOrder(T: Required<Land>): void {
  const { now, place } = follow(list(T.i, T.n), T.n), numbers = (s: string): Int16Array => new Int16Array(new Uint8Array(from(s)).buffer);
  T.i = text(now); T.xy = text(moved(numbers(T.xy), place, 2)); T.z = text(moved(numbers(T.z), place, 1));
}

/** A .json file as the website sends it. `open`: it belongs to the scenery, so lists of numbers that are written as text become steps too. Nothing else has enough of them, and a page that was open before the website knew this form can't read it: it would draw a broken wreck in its next shift. */
export async function pack(json: string, open = false): Promise<Buffer> {
  await MeshoptDecoder.ready;
  const file = JSON.parse(json) as Shape & Land, land = Boolean(file.n && file.t && file.xy && file.z && file.i); if (land) landInOrder(file as Required<Land>);
  /** Points are 28 bytes for people, 24 for animals and 20 for vehicles. In those of vehicles what stands together in a number is alike all over the shape. */
  const all = rowsOf(file), ways = new Map<string, Way>();
  /** The rows of the same name hold the same kind of numbers, so the longest of them says how all are sorted. The ground of Schiphol has 600 rows, and trying everything with each took half a minute. */
  const wayOf = (path: (string | number)[], b: Uint8Array): Way => {
    const name = (p: (string | number)[]): string => p.filter((k) => typeof k === 'string').join(' '), own = name(path); let way = ways.get(own);
    if (!way) ways.set(own, way = best(from(all.filter(([p]) => name(p) === own).reduce((x, y) => (y[1].length > x[1].length ? y : x))[1])));
    return b.length % (way[0] || 1) ? PLAIN : way;
  };
  const rows = all.map(([path, t]): Row => {
    const b = from(t), last = path.at(-1), its = path.slice(0, -1).reduce<unknown>((o, k) => (o as Record<string, unknown>)[k], file) as { verts?: number; points?: number };
    if (last === 'glb') return [path, looseModel(b), PLAIN];
    if (last === 'vb' && its.verts) return [path, loose(b, its.verts, 20), [20, 2, 0]];
    if (last === 'vb' && its.points) return [path, loose(b, its.points, 24), PLAIN];
    if (last === 'vb') throw new Error(`Nobody says how many points there are in ${path.join(' ')}`);
    if (last === 'v' && file.nv && file.stride) return [path, loose(b, file.nv, file.stride), PLAIN];
    if (last === 'bin') { try { return [path, new Uint8Array(inflateRawSync(b)), PLAIN]; } catch { return [path, b, PLAIN]; } }
    if (last === 'i' && land) return [path, b, file.n! > 65535 ? [4, 4, 2] : [2, 2, 2]];
    // Lists of triangles from meshoptimizer.
    if (last === 'ib' || last === 'i' && file.nv) return [path, b, PLAIN];
    // How people move: for every moment how each bone is turned (four numbers) and where the hip is (three). From one moment to the next that hardly changes.
    if (last === 'data' && file.bones) { const moment = (file.bones.length * 4 + 3) * 2; if (b.length % moment === 0) return [path, b, [moment, 2, 1]]; }
    return [path, b, wayOf(path, b)];
  });
  for (const [path] of rows) (path.slice(0, -1).reduce<unknown>((o, k) => (o as Record<string, unknown>)[k], file) as Record<string, unknown>)[path.at(-1)!] = 0;
  const { how, bytes } = open ? lists(file) : { how: [], bytes: [] }, newer = how.length > 0 || rows.some(([, , way]) => way[2] === 2), head = Buffer.from(JSON.stringify({ file, [newer ? 'later' : 'rows']: rows.map(([path, b, way]) => [path, b.length, ...way]), ...(how.length ? { lists: how } : {}) })), size = Buffer.alloc(4); size.writeUInt32LE(head.length);
  return Buffer.concat([size, head, ...bytes, ...rows.map(([, b, way]) => sort(b, way))]);
}
/** There is something to gain in this file. */
export const heavy = (text: string): boolean => rowsOf(JSON.parse(text)).length > 0;
