// Finds the painted cabin windows of a model, for assets/aircraft/windows.json: the skin is looked at from each side, and every dark spot
// of the size of a window in one row counts. node windows.ts <game folder> <type> <grey picture, 2048 x 1024 bytes> <height of the row> [map]
import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const [, , folder, id, grey, high, show] = process.argv, game = resolve(folder!), at = (p: string): string => pathToFileURL(join(game, p)).href, W = 2048, H = 1024, pic = readFileSync(grey!);
const { MeshoptDecoder } = await import(at('node_modules/three/examples/jsm/libs/meshopt_decoder.module.js')), { GLTFLoader } = await import(at('node_modules/three/examples/jsm/loaders/GLTFLoader.js')), { bytes } = await import(at('assets/pack/pack.js'));
await MeshoptDecoder.ready; const { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(new Uint8Array(bytes(JSON.parse(readFileSync(join(game, `assets/aircraft/${id}/model.json`), 'utf8')).glb)).buffer, '');
scene.updateMatrixWorld(true); const meta = JSON.parse(readFileSync(join(game, 'assets/aircraft/meta.json'), 'utf8'))[id!], row = Number(high), STEP = 0.01, LOW = row - 0.45, UP = 90, LONG = Math.ceil(meta.len / STEP), WIDE = Math.max(...meta.doors.filter((d: any) => d.name[0] === 'L').map((d: any) => Math.min(Math.abs(d.lo[0]), 9))) + 0.02;
const mesh = (scene as any).getObjectByName('body0'); if (!mesh) throw new Error('no body0'); const p = mesh.geometry.getAttribute('position'), uv = mesh.geometry.getAttribute('uv'), ix = mesh.geometry.index, v = mesh.position.clone();
const all: number[][] = []; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld); all.push([v.x, v.y, v.z, uv.getX(i), uv.getY(i)]); }
const spots: { y: number; h: number; w: number; z: number }[][] = [];
for (const side of [1, -1]) {
  const far = new Float32Array(LONG * UP).fill(-1), dark = new Float32Array(LONG * UP).fill(255);
  for (let t = 0; t < ix.count; t += 3) {
    const [a, b, c] = [0, 1, 2].map((k) => all[ix.getX(t + k)]!) as [number[], number[], number[]]; if ([a, b, c].every((q) => q[0]! * side < 0.3) || [a, b, c].every((q) => q[1]! < LOW) || [a, b, c].every((q) => q[1]! > LOW + 0.9)) continue;
    const g = (q: number[]): [number, number] => [(q[2]! - meta.nose) / STEP, (q[1]! - LOW) / STEP], [A, B, C] = [g(a), g(b), g(c)], den = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1]); if (Math.abs(den) < 1e-9) continue;
    for (let y = Math.max(0, Math.floor(Math.min(A[1], B[1], C[1]))); y <= Math.min(UP - 1, Math.max(A[1], B[1], C[1])); y++) for (let z = Math.max(0, Math.floor(Math.min(A[0], B[0], C[0]))); z <= Math.min(LONG - 1, Math.max(A[0], B[0], C[0])); z++) {
      const u = ((B[1] - C[1]) * (z - C[0]) + (C[0] - B[0]) * (y - C[1])) / den, w = ((C[1] - A[1]) * (z - C[0]) + (A[0] - C[0]) * (y - C[1])) / den, n = 1 - u - w; if (u < -1e-3 || w < -1e-3 || n < -1e-3) continue;
      const x = (a[0]! * u + b[0]! * w + c[0]! * n) * side, k = y * LONG + z; if (x <= far[k]! || x < 0.3 || x > WIDE) continue; far[k] = x; const s = a[3]! * u + b[3]! * w + c[3]! * n, r = a[4]! * u + b[4]! * w + c[4]! * n; dark[k] = pic[Math.min(H - 1, Math.max(0, Math.floor(r * H))) * W + Math.min(W - 1, Math.max(0, Math.floor(s * W)))]!;
    }
  }
  if (show?.startsWith('at')) { const y = Math.round((row - LOW) / STEP); console.log(side, show.slice(2).split(',').map((z) => `${z}: ${dark[y * LONG + Math.round((Number(z) - meta.nose) / STEP)]} at ${far[y * LONG + Math.round((Number(z) - meta.nose) / STEP)]!.toFixed(2)}`).join('; ')); } else if (show) { console.log(side > 0 ? 'right' : 'left'); for (let y = UP - 1; y >= 0; y -= 4) { let l = ''; for (let z = 0; z < LONG; z += 8) l += far[y * LONG + z]! < 0 ? ' ' : dark[y * LONG + z]! < 90 ? '#' : dark[y * LONG + z]! < 170 ? '+' : '.'; console.log(l); } }
  const seen = new Uint8Array(LONG * UP), found: { y: number; h: number; w: number; z: number }[] = [];
  for (let k = 0; k < LONG * UP; k++) { if (seen[k] || far[k]! < 0 || dark[k]! > 165) continue; const list = [k]; seen[k] = 1; let y0 = UP, y1 = 0, z0 = LONG, z1 = 0; for (let i = 0; i < list.length; i++) { const q = list[i]!, y = Math.floor(q / LONG), z = q % LONG; y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); for (const o of [q - 1, q + 1, q - LONG, q + LONG]) if (o >= 0 && o < LONG * UP && !seen[o] && far[o]! >= 0 && dark[o]! <= 165) { seen[o] = 1; list.push(o); } }
    const h = (y1 - y0 + 1) * STEP / 2, w = (z1 - z0 + 1) * STEP / 2; if (h > 0.1 && h < 0.3 && w > 0.08 && w < 0.26 && list.length * STEP * STEP > 2.6 * h * w) found.push({ y: LOW + (y0 + y1 + 1) / 2 * STEP, h, w, z: meta.nose + (z0 + z1 + 1) / 2 * STEP }); }
  found.sort((a, b) => a.z - b.z); spots.push(found);
}
const n = (x: number, d = 3): number => Number(x.toFixed(d)), median = (a: number[]): number => a.toSorted((x, y) => x - y)[Math.floor(a.length / 2)]!, both = spots.flat(); if (!both.length) throw new Error('no windows found');
const h = median(both.map((s) => s.h)), w = median(both.map((s) => s.w)), usual = both.filter((s) => Math.abs(s.h - h) < 0.03 && Math.abs(s.w - w) < 0.03), mz = usual.reduce((a, s) => a + s.z, 0) / usual.length, my = usual.reduce((a, s) => a + s.y, 0) / usual.length, k = usual.reduce((a, s) => a + (s.z - mz) * (s.y - my), 0) / usual.reduce((a, s) => a + (s.z - mz) ** 2, 0), slope = Math.abs(k) < 0.002 ? 0 : n(k, 5);
const kept = spots.map((l) => l.filter((s) => Math.abs(s.y - (my + slope * (s.z - mz))) < 0.1 && Math.abs(s.h - h) < 0.06).map((s) => n(s.z, 2)));
console.error(spots.map((l) => l.map((s) => `${s.z.toFixed(2)}: ${s.y.toFixed(2)} up, ${(2 * s.h).toFixed(2)} x ${(2 * s.w).toFixed(2)}`).join('; ')).join('\n')); console.log(JSON.stringify({ y: n(my - slope * mz), k: slope, h: n(h), w: n(w), z: kept }));
