// Run Verilog sources in owaveform and print what $display printed.
//   node run_owaveform.mjs module.v testbench.v
// owaveform's packages (@owaveform/grammar, @owaveform/kernel) are looked for
// from the folder named by OWAVEFORM_FROM, or else the folder the command is
// run in: `npm install @owaveform/kernel @owaveform/grammar` there first.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const from = createRequire(path.join(path.resolve(process.env.OWAVEFORM_FROM ?? process.cwd()), 'noop.js'));
const load = (name) => import(pathToFileURL(from.resolve(`@owaveform/${name}`)).href);
const { parse } = await load('grammar');
const { elaborate, simulate } = await load('kernel');
if (process.argv[2] === '--version') {
  const at = from.resolve('@owaveform/kernel');
  const pkg = path.join(at.slice(0, at.lastIndexOf('@owaveform/kernel')), '@owaveform/kernel/package.json');
  console.log(JSON.parse(fs.readFileSync(pkg, 'utf8')).version);
} else {
  const source = process.argv.slice(2).map((f) => fs.readFileSync(f, 'utf8')).join('\n');
  const sim = simulate(elaborate(parse(source)), { maxTime: 10_000_000 });
  for (const line of sim.output) console.log(line.trimEnd());
}
