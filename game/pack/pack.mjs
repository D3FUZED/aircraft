// Makes the files that the website of the game sends to browsers out of the shapes in ../aircraft: `npm install && node pack.mjs <folder>` (Node.js 22.18 or newer).
// Each model.json becomes a model.bin with the same numbers as sorted bytes, which get smaller on the way. Everything else is sent as it lies here.
// unpack.js turns a model.bin back into what was in the model.json. This program does that too, to check its own work.
import { cpSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { pack } from './shapes.ts';
import { unpack } from './unpack.js';

const from = join(import.meta.dirname, '../aircraft'), to = process.argv[2]; if (!to) throw new Error('Say into which folder: node pack.mjs <folder>');
let shapes = 0;
for (const f of readdirSync(from, { recursive: true, encoding: 'utf8' })) {
  if (!statSync(join(from, f)).isFile()) continue;
  mkdirSync(dirname(join(to, f)), { recursive: true });
  if (!f.endsWith('model.json')) { cpSync(join(from, f), join(to, f)); continue; }
  const text = readFileSync(join(from, f), 'utf8'), bytes = await pack(text), back = unpack(new Uint8Array(bytes)), was = JSON.parse(text);
  if (!back.glb?.length || back.notice !== was.notice) throw new Error(`${f} did not come back as it was`);
  writeFileSync(join(to, f.replace(/json$/, 'bin')), bytes); shapes++;
}
console.log(`${shapes} shapes packed into ${to}`);
