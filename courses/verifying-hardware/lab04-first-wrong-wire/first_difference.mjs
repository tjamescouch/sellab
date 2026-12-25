// Run two versions of a module under one testbench in owaveform and print,
// for every signal, the first time its value differs between the two runs.
//   node first_difference.mjs good.v edited.v testbench.v [--trace name,name]
// Prints one JSON object: {"first": {signal: time}, "end": time,
// "trace": {name: [[values in the first run], [values in the second]]}}.
// A traced signal is read at each falling clock edge from time 20, which is
// when the generated testbench compares. owaveform's packages are looked for
// as in lab 01's run_owaveform.mjs.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const from = createRequire(path.join(path.resolve(process.env.OWAVEFORM_FROM ?? process.cwd()), 'noop.js'));
const load = (name) => import(pathToFileURL(from.resolve(`@owaveform/${name}`)).href);
const { parse } = await load('grammar');
const { elaborate, simulate } = await load('kernel');

const [good, edited, bench] = process.argv.slice(2, 5);
const traced = process.argv[5] === '--trace' ? process.argv[6].split(',') : [];
const run = (file) => simulate(elaborate(parse(fs.readFileSync(file, 'utf8') + '\n' + fs.readFileSync(bench, 'utf8'))), { maxTime: 10_000_000 });
const a = run(good);
const b = run(edited);

// each change is [time, value, mask of unknown bits]; a signal holds a value until its next change
function firstDifference(one, two) {
  let i = 0, j = 0, v = null, w = null;
  while (i < one.length || j < two.length) {
    const t = Math.min(i < one.length ? one[i][0] : Infinity, j < two.length ? two[j][0] : Infinity);
    while (i < one.length && one[i][0] === t) v = one[i++];
    while (j < two.length && two[j][0] === t) w = two[j++];
    if (v === null || w === null || v[1] !== w[1] || v[2] !== w[2]) return t;
  }
  return -1;
}
const first = {};
for (const [name, one] of a.changes) {
  const t = firstDifference(one, b.changes.get(name) ?? []);
  if (t >= 0) first[name] = t;
}
const at = (sim, name) => {
  const out = [];
  let k = 0, v = 0;
  const list = sim.changes.get(name);
  for (let t = 20; t < sim.endTime; t += 10) {
    while (k < list.length && list[k][0] < t) v = list[k++][1];
    out.push(v);
  }
  return out;
};
const trace = Object.fromEntries(traced.map((name) => [name, [at(a, name), at(b, name)]]));
console.log(JSON.stringify({ first, end: Math.min(a.endTime, b.endTime), trace }));
