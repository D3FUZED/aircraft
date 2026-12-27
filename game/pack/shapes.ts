// Writes the files with shapes for the website. In the .json files their numbers are text, which every page can read, but which takes a third more on the way and hides from the compression what is alike.
// Here they become bytes again, sorted so that what is alike stands together. assets/pack/pack.js puts them back exactly.
import { brotliCompressSync, constants, inflateRawSync } from 'node:zlib';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

/** How a row of numbers is sorted: bytes of one entry, bytes of one number, and whether only the changes are written down. No size: as it is. */
export type Way = readonly [size: number, step: 1 | 2 | 4, change: 0 | 1];
const PLAIN: Way = [0, 1, 0];

/** The other direction of `sorted` in assets/pack/pack.js. */
export function sort(b: Uint8Array, [size, step, change]: Way): Uint8Array {
  if (!size) return b;
  const n = b.length, out = new Uint8Array(n), bits = 32 - 8 * step;
  for (let p = 0, k = 0; p < size; p += step) {
    let v = 0;
    for (let i = p; i < n; i += size, k += step) {
      let x = 0; for (let j = 0; j < step; j++) x |= b[i + j]! << 8 * j;
      if (change) { const d = (x - v) << bits >> bits; v = x; x = d << 1 ^ d >> 31; }
      for (let j = 0; j < step; j++) out[k + j] = x >> 8 * j;
    }
  }
  return out;
}

/** What is tried for a row of which nobody says what is in it. */
const WAYS: readonly Way[] = ([[2, 2], [3, 1], [4, 1], [4, 2], [6, 2], [8, 2], [10, 2], [12, 2]] as const).flatMap(([size, step]): Way[] => [[size, step, 0], [size, step, 1]]);
/** The way in which these get smallest. The website is packed better than this tries, so a way has to be clearly better than none. */
export function best(b: Uint8Array): Way {
  const small = (w: Way): number => brotliCompressSync(sort(b, w), { params: { [constants.BROTLI_PARAM_QUALITY]: 9 } }).length; let way = PLAIN, least = small(PLAIN) * 0.97;
  for (const w of WAYS) if (b.length % w[0] === 0) { const n = small(w); if (n < least) { least = n; way = w; } }
  return way;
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
/** A .json file as the website sends it. */
export async function pack(text: string): Promise<Buffer> {
  await MeshoptDecoder.ready;
  const file = JSON.parse(text) as Shape;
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
    // Lists of triangles from meshoptimizer.
    if (last === 'ib' || last === 'i' && file.nv) return [path, b, PLAIN];
    // How people move: for every moment how each bone is turned (four numbers) and where the hip is (three). From one moment to the next that hardly changes.
    if (last === 'data' && file.bones) { const moment = (file.bones.length * 4 + 3) * 2; if (b.length % moment === 0) return [path, b, [moment, 2, 1]]; }
    return [path, b, wayOf(path, b)];
  });
  for (const [path] of rows) (path.slice(0, -1).reduce<unknown>((o, k) => (o as Record<string, unknown>)[k], file) as Record<string, unknown>)[path.at(-1)!] = 0;
  const head = Buffer.from(JSON.stringify({ file, rows: rows.map(([path, b, way]) => [path, b.length, ...way]) })), size = Buffer.alloc(4); size.writeUInt32LE(head.length);
  return Buffer.concat([size, head, ...rows.map(([, b, way]) => sort(b, way))]);
}
/** There is something to gain in this file. */
export const heavy = (text: string): boolean => rowsOf(JSON.parse(text)).length > 0;
