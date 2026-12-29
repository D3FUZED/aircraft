// Opens the shape of an aircraft (model.json) so that a tool can move its corners, and packs it again. sister.mjs and neo.mjs use it.
import { readFileSync } from 'node:fs';
import { MeshoptDecoder as D } from '../../node_modules/meshoptimizer/meshopt_decoder.mjs';
import { MeshoptEncoder as E } from '../../node_modules/meshoptimizer/meshopt_encoder.js';

await D.ready; await E.ready;
export const folder = new URL('../../assets/aircraft/', import.meta.url), json = (f) => JSON.parse(readFileSync(new URL(f, folder)));
/** How a list of numbers is packed: how many there are, and how many bytes each takes. */
export const pack = (v) => v.extensions.EXT_meshopt_compression;
/** `j` says what the shape is made of, `views` are its lists of bytes, one for each of `j.bufferViews`. */
export function open(id) {
  const { notice, glb: text } = json(`${id}/model.json`), glb = Buffer.from(text, 'base64'), n = glb.readUInt32LE(12), j = JSON.parse(glb.subarray(20, 20 + n)), bin = glb.subarray(28 + n);
  return { notice, j, views: j.bufferViews.map((v) => { const x = pack(v), out = new Uint8Array(x.count * x.byteStride); D.decodeGltfBuffer(out, x.count, x.byteStride, new Uint8Array(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength)), x.mode, x.filter); return out; }) };
}
/** The file again. Every list says its own length, so it may have become longer or shorter. */
export function packed({ j, views }) {
  let read = 0, plain = 0; const parts = [];
  j.bufferViews.forEach((v, i) => {
    const x = pack(v), data = E.encodeGltfBuffer(views[i], views[i].length / x.byteStride, x.byteStride, x.mode);
    delete x.filter; x.count = views[i].length / x.byteStride; x.byteOffset = read; x.byteLength = data.length; v.byteOffset = plain; v.byteLength = views[i].length;
    const pad = new Uint8Array(Math.ceil(data.length / 4) * 4); pad.set(data); parts.push(pad); read += pad.length; plain += Math.ceil(views[i].length / 4) * 4;
  });
  j.buffers[0].byteLength = read; j.buffers[1].byteLength = plain;
  let text = JSON.stringify(j); while (Buffer.byteLength(text) % 4) text += ' ';
  const size = Buffer.byteLength(text), head = Buffer.alloc(20), next = Buffer.alloc(8); head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + size + read, 8); head.writeUInt32LE(size, 12); head.write('JSON', 16); next.writeUInt32LE(read); next.write('BIN\0', 4);
  return Buffer.concat([head, Buffer.from(text), next, ...parts]);
}
/** The lowest and the highest of a list of corners, as the file wants to know them. */
export function bounds(a, q) { const every = (c, f, from) => { let m = from; for (let e = c; e < q.length; e += 4) m = f(m, q[e]); return a.normalized ? m / 32767 : m; }; a.min = [0, 1, 2].map((c) => every(c, Math.min, Infinity)); a.max = [0, 1, 2].map((c) => every(c, Math.max, -Infinity)); }
/** Puts a line about this shape into one of the lists that are written by hand, above that of the one it was made of. */
export function line(text, type, of, own) { const all = text.split('\n').filter((q) => !q.startsWith(`"${type}"`)); all.splice(all.findIndex((q) => q.startsWith(`"${of}"`)), 0, `"${type}": ${JSON.stringify(own)},`); return all.join('\n'); }
