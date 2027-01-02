// Puts finished pictures of an airline into the game: copies them and adds their name to the list of each model.
//   node tools/paint/put.ts Pegasus               on every type of its description
//   node tools/paint/put.ts Pegasus a20n b738     on these only
import { copyFileSync, existsSync, readFileSync, writeFileSync } from 'node:fs';

const at = (f: string): URL => new URL(f, import.meta.url), json = <T>(f: string): T => JSON.parse(readFileSync(at(f), 'utf8')) as T, [name, ...types] = process.argv.slice(2);
if (!name || !existsSync(at(`airlines/${name}.json`))) throw new Error(`There is no airlines/${name}.json`);
const list = '../../assets/aircraft/meta.json', meta = json<Record<string, { paint: string[]; sheet?: string }>>(list), cuts = json<Record<string, { leave?: string[] }>>('longer.json'), { on: all, given = [] } = json<{ on: string[]; given?: string[] }>(`airlines/${name}.json`);
// Some pictures came with their model and are finer than what the kit paints. They stay.
const on = types.length ? types : all.filter((t) => !given.includes(t)), kept = types.filter((t) => given.includes(t));
if (kept.length) throw new Error(`The picture of ${name} on ${kept.join(', ')} came with the model. To replace it, take that type out of "given" in airlines/${name}.json first`);
if (!on.length) throw new Error(`Every picture of ${name} came with its model`);
for (const t of on) {
  const model = meta[t], picture = `work/out/${t}/${name}.webp`;
  if (!model) throw new Error(`The game has no model ${t}`);
  if (!existsSync(at(picture))) throw new Error(`${picture} isn't painted yet`);
  copyFileSync(at(picture), at(`../../assets/aircraft/${t}/${name}.webp`)); model.paint = [...new Set([...model.paint, name])].sort();
  // Whoever wears the pictures of this one has the new one too, unless a cut would spoil it (longer.json). Look at a new one on those as well.
  for (const [id, m] of Object.entries(meta)) if (m.sheet === t) { m.paint = model.paint.filter((p) => !cuts[id]?.leave?.includes(p)); if (cuts[id]) console.log(`Look at ${name} on ${id} too`); }
}
writeFileSync(at(list), JSON.stringify(meta)); console.log(`${name} is on ${on.join(', ')}`);
// An invented airline is worn by whoever `invented.json` names for it.
if (!['view/looks.ts', 'airlines/invented.json', '../sim/flights/specials.ts'].some((f) => new RegExp(`['"]${name}['"]|^  ${name}: `, 'm').test(readFileSync(at('../../src/client/' + f), 'utf8')))) console.log(`No airline wears it yet: add its letters to PAINT in src/client/view/looks.ts, such as ABC: ['${name}'], or if it is a special livery, to src/sim/flights/specials.ts`);
