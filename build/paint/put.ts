// Puts finished pictures of an airline into the game: copies them and adds their name to the list of each model.
//   node tools/paint/put.ts Pegasus               on every type of its description
//   node tools/paint/put.ts Pegasus a20n b738     on these only
import { copyFileSync, existsSync, readFileSync, writeFileSync } from 'node:fs';

const at = (f: string): URL => new URL(f, import.meta.url), json = <T>(f: string): T => JSON.parse(readFileSync(at(f), 'utf8')) as T, [name, ...types] = process.argv.slice(2);
if (!name || !existsSync(at(`airlines/${name}.json`))) throw new Error(`There is no airlines/${name}.json`);
const list = '../../assets/aircraft/meta.json', meta = json<Record<string, { paint: string[] }>>(list), on = types.length ? types : json<{ on: string[] }>(`airlines/${name}.json`).on;
for (const t of on) {
  const model = meta[t], picture = `work/out/${t}/${name}.webp`;
  if (!model) throw new Error(`The game has no model ${t}`);
  if (!existsSync(at(picture))) throw new Error(`${picture} isn't painted yet`);
  copyFileSync(at(picture), at(`../../assets/aircraft/${t}/${name}.webp`)); model.paint = [...new Set([...model.paint, name])].sort();
}
writeFileSync(at(list), JSON.stringify(meta)); console.log(`${name} is on ${on.join(', ')}`);
if (!readFileSync(at('../../src/client/view/looks.ts'), 'utf8').includes(`'${name}'`)) console.log(`No airline wears it yet: add its letters to PAINT in src/client/view/looks.ts, such as ABC: ['${name}']`);
