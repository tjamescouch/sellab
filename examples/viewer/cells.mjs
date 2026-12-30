// A notebook of sel, with no page in it: how a text divides into cells, and
// what running one of them means. Nothing here touches a document, so Node
// can check it (tests/test_notebook.py). notebook.mjs is the page.
//
// There is no hidden state. What a cell sees is the text of the cells above
// it, so running the third cell after editing the first gives what running
// all three from the top would.
import { Session, definitions } from "./session.mjs";
import { entries, outside, play, sections, unknownsOf } from "./figure-script.mjs";
import { read, literal } from "./npz.mjs";
import { ascii } from "./pretty.mjs";

const NAME = "[A-Za-z_][A-Za-z0-9_]*";
const BARE = new RegExp(`^${NAME}$`);
const DIRECTIVE = new RegExp(`^${NAME}\\s+(via|start|seeds|disc)\\b`);
const NPZ = new RegExp(`^(${NAME})\\s*=\\s*npz\\(\\s*"([^"]+)"\\s*,\\s*"([^"]+)"\\s*\\)\\s*(?:--.*)?$`);
const MOST = 400000;             // numbers bound from one array of a file

// The solver's word for how a selection was left. These need no remark; any
// other means the numbers are not a solution.
const SOLVED = new Set(["evaluated", "stationary", "eigen", "saddle", "root"]);
// adam and sgd take the steps they are given and test nothing, so a run that
// ends in one is neither a pass nor a failure (sellab says the same)
export const NO_VERDICT = "no convergence verdict (fixed budget)";
const judged = (g) => (g && g.status === "not converged" && /(^|>>)\s*(adam|sgd)\b[^>]*$/.test(g.solver || "")
  ? { ...g, status: NO_VERDICT } : g);
// solved, but a later fit has changed a network it was solved from
const SINCE = "solved before ";
const moved = (status) => !!status && status.startsWith(SINCE);
const UNFITTED = "untrained: ";      // that, and what is said in place of the number
// is this status a warning?
export const unsolved = (status) => !!status && !SOLVED.has(status) && status !== NO_VERDICT && !moved(status);

// What the reader is told of the solves behind a picture: "" when all is well.
// short: Map selection -> status, those SOLVED left out.
function remark(short) {
  const all = [...short], bad = all.filter(([, s]) => unsolved(s)), open = all.filter(([, s]) => s === NO_VERDICT);
  return [
    bad.length && `NOT CONVERGED: ${bad.map(([n, s]) => (s === "not converged" ? n : `${n} (${s})`)).join(", ")}. What is made from it is where the search stopped, not a solution.`,
    open.length && `No convergence verdict (fixed budget): ${open.map(([n]) => n).join(", ")}.`,
    ...all.filter(([, s]) => moved(s)).map(([n, s]) => `OUT OF DATE: ${n} was ${s} changed a network it reads, and was not solved again.`),
  ].filter(Boolean).join(" ");
}

const comment = (e) => /^(--|#)/.test(e);
const word = (e) => (/^:(\w+)/.exec(e) || [])[1];
const bare = (e) => BARE.test(e.trim());
const names = (text) => { const d = definitions(text); return [...d.values, ...d.functions]; };
const isDefinition = (e) => !e.startsWith(":") && !comment(e) && !bare(e);

// The cells of a notebook: a run of definitions; a selection named alone,
// which is solved; each :panel with its layers; every other command.
// A blank line ends a run of definitions.
export function split(text) {
  const cells = [];
  let kind = "", blank = false;
  const start = (k, line) => { cells.push([line]); kind = k; };
  for (const line of text.replace(/\r/g, "").split("\n")) {
    if (!line.trim()) { blank = true; continue; }
    const cmd = word(line), last = cells[cells.length - 1];
    if (/^\s/.test(line) && last) last.push(line);
    else if (cmd === "panel") start("figure", line);
    else if (cmd === "add" || cmd === "figure") {
      if (kind === "figure") last.push(line); else start("figure", line);
      if (cmd === "figure") kind = "done";
    } else if (["data", "load", "use", "dark", "light"].includes(cmd)) {
      if (kind === "define" && !blank) last.push(line); else start("define", line);
    } else if (cmd) start("command", line);
    else if (bare(line)) start("bare", line);
    // how a selection is solved belongs with it
    else if (kind === "define" && (!blank || DIRECTIVE.test(line))) last.push(line);
    else if (kind === "define" && last.every(comment)) last.push("", line);
    else start("define", line);
    blank = false;
  }
  return cells.map((c) => c.join("\n"));
}

// Take definitions into a session, in order: a name given again replaces what
// it was, and the lines of a recurrence (its base, its step) stay together.
function take(session, list) {
  let batch = [], seen = new Set();
  const flush = () => { if (batch.length) session.addProgram(batch.join("\n")); batch = []; seen = new Set(); };
  for (const e of list) {
    const m = new RegExp(`^(${NAME})\\s*(?:\\([^)]*\\)\\s*)?=(?!=)`).exec(e);
    if (m && seen.has(m[1])) flush();
    names(e).forEach((n) => seen.add(n));
    const lines = called(e, () => { flush(); return session; });
    batch.push(...lines);
  }
  flush();
}

// `rosen(d)` alone runs a function, and sellab then reads what its `where`
// names (x and y, say) as that call's traces. So does this.
function called(e, sessionNow) {
  const m = new RegExp(`^(${NAME})\\((.*)\\)\\s*$`).exec(e);
  if (!m || e.includes("=")) return [e];
  const session = sessionNow(), def = session.entries.find((d) => d.functions.includes(m[1]));
  const cut = def ? def.text.search(/^\s+where\s/m) : -1;
  if (cut < 0) return [];
  const args = /\(([^)]*)\)/.exec(def.text)[1], where = def.text.slice(cut).replace(/^\n+/, "");
  const taken = new Set([...session.names(), ...args.split(",").map((a) => a.trim())]);
  const own = [...where.matchAll(new RegExp(`(?:^\\s*where\\s+|^\\s+)(${NAME})\\s*(?:\\[[^\\]]*\\])?\\s*=(?!=)`, "gm"))].map((w) => w[1]);
  return [...new Set(own)].filter((n) => !taken.has(n))
    .flatMap((n) => [`${m[1]}__${n}(${args}) = ${n}\n${where}`, `${n} = ${m[1]}__${n}(${m[2]})`]);
}

// "## name" sections, as in figures.txt; a text without any is one notebook
export function parts(text) {
  const s = sections(text);
  return Object.keys(s).length ? s : { "": text };
}

export class Notebook {
  // fetchFile(path) -> ArrayBuffer, or null when there is no such file.
  // exec(source, targets) -> {ok, message, get(name), all}, as play() wants;
  // all is every result by name, those of selections solved on the way too.
  // traces: the *_traces.npz files beside the notebook, for :use of a folder.
  constructor(cells, { fetchFile, exec, traces = [] }) {
    this.cells = cells.map((text) => ({ text, effect: null }));
    this.fetchFile = fetchFile;
    this.solve = exec;
    this.traces = traces;
    this.files = new Map();
    this.sampled = new Map();
    this.named = new Set();                 // the names given alone above the cell that runs
    this.asked = new Map();                 // what a selection is made from -> its unknowns
    this.probed = new Map();                // a program of probes -> the weights each reads
  }

  // a new text for a cell: what later cells took from it is no longer known
  edit(k, text) {
    this.cells[k].text = text;
    this.forget(k);
  }
  forget(k) { for (const c of this.cells.slice(k)) c.effect = null; }

  // A layer already sampled from the same program is not sampled again, so
  // a figure of three panels is not three times the work when stepped through.
  //
  // held: Map name -> {text, short}, the numbers :data read from solves above.
  // What reads one, however far on, stands no better than that solve did.
  async exec(source, targets, held = new Map()) {
    let message = misread(source, targets);
    if (message) return { ok: false, message };
    const text = spelt(source), r = await this.sample(source, targets, held);
    for (const { sel, path } of dotted(text, targets)) {
      const w = named(await this.unknowns(text, sel, r.all), path);
      if (w) message = message || refusal(sel, w);
    }
    return message ? { ok: false, message } : r;
  }

  // The verdicts behind each target: Map target -> Map solve -> status, those
  // SOLVED left out. They follow the numbers. A fit writes weights, and each
  // weight keeps the record of the fit that wrote it last; what is computed
  // takes the records of the weights and the solves it read, as they stood
  // when it read them. `all` is in the order the solver finished them. A solve
  // that read a weight which a later fit has written, as when two networks are
  // fitted on each other, is not SOLVED any more to what reads it from there on.
  async verdicts(text, targets, all, held) {
    const own = new Map([...all].map(([n, g]) => [n, judged(g).status]).filter(([, s]) => s && !SOLVED.has(s)));
    for (const [n, message] of await this.untrained(text, all)) own.set(n, UNFITTED + message);
    const out = new Map(targets.map((t) => [t, new Map()]));
    const trains = (g) => (g.params || []).map((p) => p.name).filter((n) => n.includes("."));
    const solves = [...all].filter(([, g]) => g.params && g.params.length), defs = definedIn(text);
    // By names: does m read a network that n fits and m does not? Not by the
    // weights m lists, for those of a network not yet fitted are among them.
    const under = (m, n) => fitted(defs, n).some((x) => networks(defs, [m], mentions).includes(x) && !fitted(defs, m).includes(x));
    if (!own.size && ![...held.values()].some((d) => d.short.size) && !solves.some(([m], i) => solves.slice(i + 1).some(([n]) => under(m, n)))) return out;
    const unknowns = new Map([...unknownsOf(text), ...solves.map(([n, g]) => [n, g.params.map((p) => p.name)])]);
    const ask = solves.some(([, g]) => trains(g).length)
      ? [...new Set([...solves.map(([n]) => n), ...targets])].filter((n) => reached(defs, [n]).some((m) => LAYER.test(defs.get(m)[0]))) : [];
    const reads = await this.weights(text, ask, all);
    // `@ body` writes all it reads
    const writes = (n) => ((defs.get(n) || []).map(chooser).some((c) => c && c.binds === null) && reads.get(n)) || fitted(defs, n);
    const weights = new Map(), done = new Map();      // weight -> record; solve -> record
    const record = (n, wrote = []) => {
      const got = readBy(text, n, { own, unknowns, held, done });
      for (const w of reads.get(n) || (reads.has(n) ? [...weights.keys()] : [])) {
        if (!wrote.includes(w)) for (const [s, status] of weights.get(w) || []) got.set(s, status);
      }
      return got;
    };
    solves.forEach(([n, g], i) => {
      const mine = trains(g).length ? writes(n) : [], got = record(n, mine);
      for (const [m] of solves.slice(0, i)) {
        const read = reads.get(m);
        if (!done.get(m).has(m) && under(m, n) && (!read || mine.some((w) => read.includes(w)))) done.get(m).set(m, SINCE + n);
      }
      done.set(n, got);
      for (const w of mine) weights.set(w, got);
    });
    for (const t of targets) {
      out.set(t, new Map(done.get(t) || record(t)));
      // one whose unknowns could not be made out: too much said, not too little
      for (const [n, status] of own) if (!unknowns.has(n)) out.get(t).set(n, status);
    }
    return out;
  }

  // The solves that read a network nothing had trained when they ran: Map
  // solve -> what to tell the reader. The module solves for that network's
  // weights too and then lets them go, so the answer goes with no weights that
  // anyone can see. `@ body` trains all it reads, so it is never one of them.
  async untrained(text, all) {
    const defs = definedIn(text), fresh = new Map(), trained = new Set(), out = new Map();
    for (const [n, g] of all) {
      if (!g.params || !g.params.length) continue;
      // `y = far` is given far's answer, and is no solve of its own
      if ((defs.get(n) || []).some((e) => all.has(e.replace(/^[^=]*=/, "").trim()))) continue;
      const mine = fitted(defs, n), within = playersIn(defs, n, all);
      const left = networks(defs, [n], mentions).filter((x) => !networks(defs, [x], mentions).length && !mine.includes(x) && !within.has(x) && !trained.has(x));
      if (left.length && g.params.some((p) => p.name.includes("."))) fresh.set(n, left);
      mine.forEach((x) => trained.add(x));
    }
    // a network it mentions is not yet one whose weights it reads
    const reads = await this.weights(text, [...fresh.keys()], all);
    for (const [n, left] of fresh) {
      const nets = left.filter((x) => !reads.get(n) || reads.get(n).includes(x));
      if (nets.length) out.set(n, unfitted(n, nets));
    }
    return out;
  }

  // The networks each of `names` reads weights of, by the solver's own answer:
  // Map name -> [network, or the weight itself where a function made it], null
  // where it gave none. The solver numbers its layers by the order a program
  // comes to them, which is another in the next program, so each network is
  // asked for its own weights beside the rest. A selection that names no unknown
  // solves for every weight its body reads and lists them, so each expression
  // is made the body of one, which is left where it starts. The solves in
  // `all` stand in it as the numbers they came to.
  async weights(text, names, all) {
    if (!names.length) return new Map();
    const defs = definedIn(text), solved = new Map([...all].filter(([, g]) => g.params && g.params.length));
    const isSolve = (n) => solved.has(n) || (defs.get(n) || []).some((e) => chooser(e));
    const base = entries(text).filter((e) => !comment(e) && !isSolve(owner(e)));
    const small = (a) => a.data && a.data.length && a.data.length <= MOST, given = new Set();
    for (const [n, g] of solved) {
      if (small(g)) base.push(`${n} = ${literal(g)}`);
      for (const p of g.params) {
        if (p.name.includes(".") || defs.has(p.name) || given.has(p.name) || !small(p)) continue;
        given.add(p.name);
        base.push(`${p.name} = ${literal(p)}`);
      }
    }
    const probe = (n, k) => {
      const head = solved.has(n) && chooser(defs.get(n)[0]), args = head ? solved.get(n).params.filter((p) => !p.name.includes(".") && small(p)) : [];
      const call = args.length ? `(${args.map(literal).join(", ")})` : "", of = args.length ? `(${args.map((p) => p.name).join(", ")})` : "";
      return `${head ? `probe${k}_of${of} = ${head.body.replace(/\?\s*(?=[A-Za-z_])/g, "")}\n` : ""}` +
        `probe${k}_ = @ sum(${head ? `probe${k}_of${call}` : n}) + (?probe_u - 1)^2\nprobe${k}_ via adam(0.0, 1)`;
    };
    const nets = networks(defs, names, mentions).filter((x) => !networks(defs, [x], mentions).length);
    const own = nets.map((x, k) => `probe${k}_net = @[${x}] (?probe_v - 1)^2\nprobe${k}_net via adam(0.0, 1)`);
    const run = async (which) => {
      const program = [...base, ...which.map(probe), ...own].join("\n");
      if (!this.probed.has(program)) {
        if (this.probed.size > 200) this.probed.clear();
        const r = await this.solve(program, [...which.map((_, k) => `probe${k}_`), ...nets.map((_, k) => `probe${k}_net`)]);
        const listed = (n) => {
          const g = r.ok && r.get(n);
          return g && g.params && g.params.length ? g.params.map((p) => p.name).filter((p) => p.includes(".")) : null;
        };
        const of = new Map(nets.flatMap((x, k) => (listed(`probe${k}_net`) || []).map((w) => [w, x])));
        this.probed.set(program, which.map((_, k) => {
          const got = listed(`probe${k}_`);
          return got && [...new Set(got.map((w) => of.get(w) || w))];
        }));
      }
      return this.probed.get(program);
    };
    let got = await run(names);
    if (got.includes(null) && names.length > 1) {
      got = [];
      for (const n of names) got.push((await run([n]))[0]);
    }
    return new Map(names.map((n, k) => [n, got[k]]));
  }

  // The solves named in a cell above that trained a network `targets` read,
  // or one that such a fit read. The module runs by itself only those that
  // name the network directly; at the prompt it keeps what any of them gave.
  trained(text, targets) {
    const defs = definedIn(text), nets = new Set(networks(defs, targets)), found = new Set();
    const left = new Set([...defs.keys()].filter((n) => defs.get(n).some((e) => chooser(e))));
    for (let more = nets.size > 0; more;) {
      more = false;
      for (const s of left) {
        const own = networks(defs, [s]);
        if (!own.some((n) => nets.has(n))) continue;
        own.forEach((n) => nets.add(n));
        found.add(s);
        left.delete(s);
        more = true;
      }
    }
    return [...this.named].filter((s) => !targets.includes(spelt(s)) && found.has(spelt(s)));
  }

  // What selection `sel` solves for, by the solver's own answer: from `all`,
  // what a run has just given, or else by solving it. Asked once for as long
  // as nothing it is made from changes. [] when it is no selection.
  async unknowns(source, sel, all) {
    const made = [];
    follow(source, [sel], (n, own) => { made.push(...own); return own.flatMap((e) => e.match(new RegExp(NAME, "g")) || []); });
    const key = made.join("\n");
    if (this.asked.has(key)) return this.asked.get(key);
    let g = all && all.get(sel);
    if (!g) {
      if (!made.length || !/@|\barg(min|max)\b|\b(min|max)\s*\[/.test(made[0])) return [];
      const r = await this.solve(source, [sel]);
      g = r.ok && r.get(sel);
      if (!g) return unknownsOf(source).get(sel) || [];
    }
    const own = (g.params || []).map((p) => p.name);
    this.asked.set(key, own);
    return own;
  }

  async sample(source, targets, held) {
    const text = spelt(source), also = this.trained(text, targets.map(spelt));
    const before = JSON.stringify([also, [...held].map(([n, d]) => [n, ...d.short])]);
    const key = (n) => {
      const own = source.match(new RegExp(`^${n}(\\[[^\\]]*\\])? = .*(\\n[ \\t].*)*`, "m"));
      const program = source.replace(/^fig\d+_\w+(\[[^\]]*\])? = .*(\n[ \t].*)*\n?/gm, "");
      return own ? `${own[0]}\n${program}\n-- ${before}` : null;
    };
    const have = new Map(), left = [], short = new Map();
    for (const n of targets) {
      const k = /^fig\d+_\w+$/.test(n) ? key(n) : null;
      if (k && this.sampled.has(k)) {
        const g = this.sampled.get(k);
        have.set(n, g.value);
        g.short.forEach((status, s) => short.set(s, status));
      } else left.push(n);
    }
    if (left.length === 0) return { ok: true, short, get: (n) => have.get(n) };
    const r = await this.solve(inOrder(source, left), [...left, ...also]);
    if (!r.ok) return r;
    const all = r.all || new Map(), said = await this.verdicts(text, left.map(spelt), all, held);
    for (const mine of said.values()) for (const status of mine.values()) if (status.startsWith(UNFITTED)) return { ok: false, message: status.slice(UNFITTED.length) };
    if (this.sampled.size > 200) this.sampled.clear();
    for (const n of left) {
      const k = /^fig\d+_\w+$/.test(n) ? key(n) : null, mine = said.get(spelt(n));
      mine.forEach((status, s) => short.set(s, status));
      if (k && r.get(n)) this.sampled.set(k, { value: judged(r.get(n)), short: mine });
    }
    return { ok: true, short, all, get: (n) => have.get(n) || judged(r.get(n)) };
  }

  async file(path, near) {
    // beside the program that was loaded, or beside the notebook
    for (const p of new Set([near + path, path])) {
      if (!this.files.has(p)) this.files.set(p, await this.fetchFile(p));
      if (this.files.get(p)) return this.files.get(p);
    }
    throw new Error(`${path} could not be fetched`);
  }
  async npz(path, near) { return read(await this.file(path, near)); }

  // A cell's text with what it reads from files put in its place:
  // {script, near, notes}. near is the folder later files are looked for in.
  async resolve(text, near) {
    const out = [], notes = [];
    const put = (name, a) => {
      if (!a.data) throw new Error(`${name} is text, not numbers`);
      if (a.data.length > MOST) throw new Error(`${name} has ${a.data.length} numbers: too many to read here`);
      out.push(`${name} = ${literal(a)}`);
      notes.push({ name, shape: a.shape });
    };
    for (const e of entries(text)) {
      if (comment(e)) continue;
      const m = NPZ.exec(e), cmd = word(e), arg = e.replace(/^:\w+\s*/, "").trim();
      if (m) {
        const z = await this.npz(m[2], near);
        if (!z[m[3]]) throw new Error(`${m[2]} has no array "${m[3]}"; it has ${Object.keys(z).join(", ")}`);
        put(m[1], z[m[3]]);
      } else if (cmd === "load") {
        const body = new TextDecoder().decode(await this.file(arg, near));
        near += arg.replace(/[^/]*$/, "");
        const inner = await this.resolve(body, near);
        out.push(inner.script);
        notes.push(`${arg.split("/").pop()} defines ${names(inner.script).join(", ")}.`);
      } else if (cmd === "use" && (/\.npz$/.test(arg) || arg.includes("/") || this.traces.some((f) => f.startsWith(`${arg}/`)))) {
        const list = /\.npz$/.test(arg) ? [arg] : this.traces.filter((f) => f.startsWith(`${arg.replace(/\/$/, "")}/`));
        if (!list.length) throw new Error(`no *_traces.npz files in ${arg}`);
        const read1 = [];
        for (const f of list) read1.push(await this.npz(f, near));
        for (const [name, a] of bindTraces(read1)) put(name, a);
      } else if (cmd === "use") {
        notes.push(`:use ${arg} is one of sellab's own loaders, which run in Python: what it binds is not here.`);
      } else if (cmd !== "dark" && cmd !== "light") out.push(e);
    }
    return { script: out.join("\n"), near, notes };
  }

  // The first cell of the figure cell k draws on. Its panels are drawn with
  // it, so each cell shows the figure as far as it has come.
  figureStart(k) {
    let at = k;
    if (!/^:(panel|add|figure)\b/m.test(this.cells[k].text)) return k;
    for (let j = k - 1; j >= 0; j -= 1) {
      const t = this.cells[j].text;
      if (/^:figure\b/m.test(t)) break;
      if (/^:(panel|add)\b/m.test(t)) at = j;
    }
    return at;
  }

  // Run cell k. hooks: figure(f), values([{name, shape, data, status}]),
  // compare({a, b, shape, x, y, d}), note(text), stopped(). Throws what the
  // reader should be told.
  async run(k, hooks) {
    const session = new Session(), first = this.figureStart(k), mine = this.cells[k].text;
    const solved = [];                      // selections named above, latest last
    const held = new Map();                 // what :data read above, and from what solve
    let near = "", script = "";
    this.named = new Set();
    for (let j = 0; j <= k; j += 1) {
      const cell = this.cells[j], r = await this.resolve(cell.text, near);
      near = r.near;
      if (j === k) this.say(r.notes, hooks);
      if (j >= first) { script += `${r.script}\n`; continue; }
      // a cell above gives this one its definitions; its pictures are its own
      take(session, entries(r.script).filter(isDefinition));
      if (/^:(data|follow|add\s+follow)\b/m.test(r.script)) {
        if (!cell.effect) cell.effect = await this.effect(session, r.script, hooks, held);
        take(session, cell.effect.map((d) => d.text));
        for (const d of cell.effect) for (const n of d.names) held.set(n, d);
      }
      for (const e of entries(r.script)) if (bare(e)) { solved.push(e.trim()); this.named.add(e.trim()); }
    }
    // sel may use a name before the line that defines it, so what only the
    // cells below define is given too, where something here uses it
    const above = new Set([...session.names(), ...session.entries.flatMap((e) => e.functions), ...names(script)]);
    const used = new Set([...session.entries.flatMap((e) => entries(spelt(e.text)).flatMap(mentions)), ...(spelt(script).match(new RegExp(NAME, "g")) || [])]);
    const below = this.cells.slice(k + 1).flatMap((c) => entries(c.text)).filter((e) => isDefinition(e) && !NPZ.test(e)).filter((e) => {
      const own = names(e);
      return own.length ? own.every((n) => !above.has(n)) : !above.has(e.split(/\s/)[0]);
    });
    const taken = new Set();
    for (let more = true; more;) {
      more = false;
      for (const e of below) {
        // `@[net]` does not give the net that a cell above defines, it changes it
        const own = [owner(spelt(e)), ...names(spelt(e)), ...[...unknownsOf(spelt(e)).values()].flat().filter((n) => !above.has(n))];
        if (taken.has(e) || !own.some((n) => used.has(n))) continue;
        taken.add(e);
        mentions(spelt(e)).forEach((n) => used.add(n));
        own.forEach((n) => used.add(n));
        more = true;
      }
    }
    for (const e of below) if (taken.has(e)) session.addProgram(e);
    let list = entries(script);
    if (list.some((e) => isDefinition(e) && names(e).length === 0 && !DIRECTIVE.test(e))) {
      const reads = this.with(session, []);
      list = list.flatMap((e) => {
        if (!isDefinition(e)) return [e];
        const got = called(e, () => reads);
        take(reads, [e]);
        return got;
      });
      script = `${list.join("\n")}\n`;
    }
    const land = list.map((e) => /^:landscape\s+(.+)$/s.exec(e)).find(Boolean);
    if (land) { take(session, list.filter(isDefinition)); await this.landscape(session, land[1], hooks, held); return; }
    const pair = list.map((e) => /^:compare\s+(.+?)\s*;\s*(.+)$/s.exec(e)).find(Boolean);
    if (pair) { await this.compare(session, list, pair[1], pair[2], hooks, held); return; }
    if (list.every(isDefinition)) { await this.define(session, script, mine, hooks, held); return; }
    if (list.every(bare)) { await this.show(session, list.map((e) => e.trim()), hooks, held); return; }
    if (list.every((e) => isDefinition(e) || word(e) === "data")) {
      const got = await this.effect(this.with(session, list), script, hooks, held);
      this.cells[k].effect = got;
      this.say(got.map((d) => `${d.text.split(/\s*=/)[0]} is ${d.path ? `${d.path[1]} of the solve ${d.path[0]}` : "read from the solve"}.`), hooks);
      this.warn(new Map(got.flatMap((d) => [...d.short])), hooks);
      return;
    }
    if (/^:(panel|add)\b/m.test(script) && !/^:figure\b/m.test(script)) script += ":figure\n";
    // which solve an unknown is read from goes by the latest one named, so
    // those named above are named again; they are not solved again for it
    const again = solved.filter((n, i) => solved.lastIndexOf(n) === i && !list.some((e) => e.trim() === n));
    const short = new Map();
    await play(session, [...again, script].join("\n"), {
      ...hooks,
      exec: async (source, targets) => {
        const left = targets.filter((t) => !again.includes(t));
        if (!left.length && targets.length > 1) return { ok: true, get: () => undefined };
        const r = await this.exec(source, left.length ? left : targets, held);
        for (const [n, status] of r.short || []) short.set(n, status);
        return r;
      },
    });
    this.warn(short, hooks);
  }

  warn(short, hooks) {
    const text = remark(short);
    if (text) hooks.note(text);
  }

  say(notes, hooks) {
    const read = notes.filter((n) => typeof n !== "string");
    for (const n of notes) if (typeof n === "string") hooks.note(n);
    if (read.length) {
      hooks.note(`Read ${read.map((n) => `${n.name} (${n.shape.length ? n.shape.join(" × ") : "one number"})`).join(", ")}.`);
    }
  }

  with(session, list) {
    const s = new Session();
    s.entries = session.entries.map((e) => ({ ...e }));
    s.nextId = session.nextId;
    take(s, list.filter(isDefinition));
    return s;
  }

  // what a cell with :data or :follow leaves behind: definitions, each
  // {text, names, short}, with how the solve it was read from was left
  async effect(session, script, hooks, held) {
    const left = new Map(), found = new Map(), paths = new Map();   // name -> its selection; selection -> short
    for (const m of script.matchAll(new RegExp(`^:data\\s+(${NAME})\\s*=\\s*(${NAME})\\.(\\S+)`, "gm"))) paths.set(m[1], [m[2], m[3]]);
    for (const m of script.matchAll(new RegExp(`^:data\\s+(${NAME})\\s*=\\s*(${NAME})`, "gm"))) left.set(m[1], m[2]);
    for (const m of script.matchAll(new RegExp(`^:(?:add\\s+)?follow\\s+(${NAME})\\s+(${NAME})\\s*=`, "gm"))) left.set(m[2], m[1]);
    const probe = this.with(session, []);
    const wanted = entries(script).filter((e) => isDefinition(e) || word(e) === "data" || /^:(add\s+)?follow\b/.test(e));
    const exec = async (source, targets) => {
      const r = await this.exec(source, targets, held);
      for (const t of targets) found.set(t, new Map([...(found.get(t) || []), ...(r.short || [])]));
      return r;
    };
    await play(probe, wanted.join("\n"), { exec, figure: () => {}, note: hooks.note, stopped: hooks.stopped });
    return probe.entries.filter((e) => e.values.some((n) => left.has(n))).map((e) => ({
      text: e.text, names: e.values, path: e.values.map((n) => paths.get(n)).find(Boolean), short: new Map(e.values.flatMap((n) => [...(found.get(left.get(n)) || [])])) }));
  }

  // Definitions are taken in and not solved, as at sellab's prompt, where
  // naming a selection solves it. A notebook that never names one or draws
  // anything (a plain program) has its values and selections shown here.
  async define(session, script, mine, hooks, held) {
    take(session, entries(script));
    const message = misread(session.source(), names(mine));
    if (message) throw new Error(message);
    const asks = this.cells.some((c) => entries(c.text).some((e) => bare(e) || (word(e) && word(e) !== "dark" && word(e) !== "light")));
    const read = new Set(entries(mine).map((e) => NPZ.exec(e)).filter(Boolean).map((m) => m[1]));
    const d = definitions(script), targets = asks ? [] : d.values.filter((n) => !read.has(n));
    if (targets.length) await this.show(session, targets, hooks, held);
    else {
      const own = names(entries(mine).filter((e) => !NPZ.test(e)).join("\n"));
      if (own.length) hooks.note(`Defined ${own.join(", ")}.`);
    }
  }

  async show(session, targets, hooks, held) {
    const r = await this.exec(session.source(), targets, held);
    if (!r.ok) throw new Error(r.message);
    hooks.values(targets.map((n) => ({ ...r.get(n), name: n })).filter((v) => v.data));
    // a selection's own card has its status on it
    this.warn(new Map([...r.short].filter(([n, s]) => !targets.includes(n) || moved(s))), hooks);
  }

  async compare(session, list, a, b, hooks, held) {
    take(session, list.filter(isDefinition));
    // a side that is one solve's unknown and nothing else is that tensor, as
    // at the prompt; anything more is an expression
    const source = session.source(), text = spelt(source), told = unknownsOf(text), sides = [];
    for (const [name, side] of [["cmp_a", a], ["cmp_b", b]]) {
      const m = new RegExp(`^(${NAME})\\.(${NAME}(?:\\.${NAME})*)$`).exec(spelt(side).trim());
      const one = m && ((told.get(m[1]) || []).includes(m[2]) || (await this.unknowns(text, m[1])).includes(m[2]));
      if (one) hooks.note(`${side}: ${m[2]} of the solve ${m[1]}.`);
      sides.push(one ? { target: m[1], pick: (g) => g.params.find((p) => p.name === m[2]) }
        : { target: name, line: `${name} = ${side}\n`, pick: (g) => g });
    }
    const r = await this.exec(source + sides.map((s) => s.line || "").join(""), [...new Set(sides.map((s) => s.target))], held);
    if (!r.ok) throw new Error(r.message);
    const [x, y] = sides.map((s) => s.pick(r.get(s.target)));
    if (!x || !y) throw new Error(`there is no ${x ? b : a} in the solve`);
    if (x.shape.join() !== y.shape.join()) {
      throw new Error(`${a} is ${x.shape.join(" × ") || "one number"} and ${b} is ${y.shape.join(" × ") || "one number"}: they cannot be compared`);
    }
    let worst = 0, sum = 0, n = 0;
    const d = Float64Array.from(x.data, (v, i) => v - y.data[i]);
    for (const v of d) if (Number.isFinite(v)) { worst = Math.max(worst, Math.abs(v)); sum += v * v; n += 1; }
    if (!n) throw new Error(`${a} and ${b} share no finite entry`);
    const say = (v) => String(+v.toPrecision(4));
    hooks.compare({ a, b, shape: x.shape, x: x.data, y: y.data, d });
    // what no difference can be taken of, and is not the same either
    const odd = d.filter((v, i) => !Number.isFinite(v) && !Object.is(x.data[i], y.data[i])).length;
    hooks.note(`${a} less ${b}: at most ${say(worst)}, RMS ${say(Math.sqrt(sum / n))}` +
               (n < d.length ? `, over the ${n} of ${d.length} entries that are finite.` : ".") +
               (odd ? ` NOT the same: ${odd} of ${d.length} entries are not finite on one side and different on the other, outside those numbers.` : ""));
    this.warn(r.short, hooks);
  }
}

Notebook.prototype.landscape = async function landscape(session, arg, hooks, held) {
  // The objective over a window around the answer, for a selection of two
  // numbers: its body, read as a function of them.
  const [sel, window = ""] = arg.split(";").map((t) => t.trim());
  const def = session.entries.find((e) => e.values.includes(sel) && /=\s*@/.test(e.text));
  if (!def) throw new Error(`${sel} is not a selection`);
  const head = /=\s*@([+-]?)\[((?:[^\[\]]|\[[^\]]*\])*)\]/.exec(def.text);
  const ends = window.split(",").map((t) => /^(.+?)\.\.(.+)$/.exec(t.trim()));
  const two = head && new RegExp(`^\\s*(${NAME})\\s*:\\s*R\\s*,\\s*(${NAME})\\s*:\\s*R\\s*$`).exec(head[2]);
  const pair = head && new RegExp(`^\\s*(${NAME})\\s*:\\s*\\[2\\]\\s*(>=\\s*0)?\\s*$`).exec(head[2]);
  if ((!two && !pair) || ends.length !== 2 || ends.some((m) => !m)) {
    hooks.note("Here :landscape draws a selection of two numbers over a window you give, as in  :landscape fit ; 0..1, 0..1. sellab draws the others.");
    return;
  }
  const [a, b] = two ? [two[1], two[2]] : ["first_", "second_"], label = two ? [a, b] : [`${pair[1]}[0]`, `${pair[1]}[1]`];
  let body = def.text.slice(head.index + head[0].length).replace(/\s+$/, "");
  if (pair) {
    const as = `${pair[1]} = [${a}, ${b}]`;
    body = /^\s+where\s/m.test(body) ? body.replace(/^(\s+)where\s/m, `$1where ${as}\n$1      `) : `${body}\n  where ${as}`;
  }
  const r = await this.exec(session.source(), [sel], held);
  if (!r.ok) throw new Error(r.message);
  const fit = r.get(sel), at = two ? fit.params.map((p) => p.data[0]) : Array.from(fit.params[0].data);
  session.addProgram(`objective_(${a}, ${b}) =${/^\s*\n/.test(body) ? body.replace(/^\s*\n/, "\n") : ` ${body.trimStart()}`}`);
  const over = `${a}=${ends[0][1]}..${ends[0][2]}, ${b}=${ends[1][1]}..${ends[1][2]}`;
  const show = (v) => String(+v.toPrecision(6)), better = head[1] === "+" ? "higher" : "lower", sign = head[1] === "+" ? -1 : 1;
  await play(session, [
    `:panel ${sel}: the objective around the answer (${fit.status}) ; ${label[0]} ; ${label[1]} ; xlim=${ends[0][1]}..${ends[0][2]}, ylim=${ends[1][1]}..${ends[1][2]}`,
    `:add image objective_(${a}, ${b}) ; ${over} ; n=61, bar`,
    `:add lines objective_(${a}, ${b}) ; ${over} ; n=61, levels=16`,
    `:add points [[${show(at[0])}, ${show(at[1])}]] ; size=60 ; as the answer`, ":figure"].join("\n"), {
    ...hooks,
    exec: (source, targets) => this.exec(source, targets),
    figure: (f) => {
      hooks.figure(f);
      const z = f.panels[0] && f.panels[0].layers.find((l) => l.kind === "image");
      if (!z) return;
      let k = -1;
      z.z.forEach((v, i) => { if (Number.isFinite(v) && (k < 0 || sign * v < sign * z.z[k])) k = i; });
      const beat = k >= 0 && sign * z.z[k] < sign * fit.objective - 1e-6 * (1 + Math.abs(fit.objective));
      const [x0, x1, y0, y1] = z.extent, x = x0 + (x1 - x0) * (k % z.w) / (z.w - 1), y = y0 + (y1 - y0) * Math.floor(k / z.w) / (z.h - 1);
      hooks.note(beat ? `A ${better} point is in view: ${show(z.z[k])} at ${show(x)}, ${show(y)}, against ${show(fit.objective)} at the answer.`
        : `Nothing ${better} than the answer (${show(fit.objective)}) among the ${z.w} × ${z.h} points drawn.`);
    },
  });
  this.warn(r.short, hooks);
};

// θ and theta are one name to sel, and the module answers with the second
const spelt = (text) => text.replace(/[\u0370-\u03ff]/g, (c) => ascii(c));

// `e` up to `at`, without what is closed by then: groups in parentheses, the
// items of a list or a call before this one, earlier lines of a `where`. The
// bracket of a binder stays, for what it names holds after it.
function reach(e, at) {
  const line = [...e.slice(0, at).matchAll(new RegExp(`(?:\\bwhere\\b|\\n)\\s*${NAME}\\s*(?:[(\\[][^)\\]]*[)\\]])?\\s*=(?!=)`, "g"))].pop();
  const start = line ? line.index + line[0].length : 0, stack = [];
  let out = "";
  for (const ch of e.slice(start, at)) {
    const top = stack[stack.length - 1];
    if (ch === "(" || ch === "[") {
      stack.push({ at: out.length, binder: ch === "[" && /([+*^%@]|@[+-]|\b(sum|prod|min|max|argmin|argmax|softmin|softmax|int|all|any|E))\s*$/.test(out) });
      out += ch;
    } else if (ch === ")" || ch === "]") {
      const s = stack.pop();
      out = s && !s.binder ? `${out.slice(0, s.at)}_` : out + ch;
    } else if (ch === "," && top && !top.binder) out = out.slice(0, top.at + 1);
    else out += ch;
  }
  return { head: line ? line[0].replace(/^\s*(where\b)?\s*/, "") : "", text: out };
}

// Does the definition `e` give `name` a meaning of its own at `at`? As an
// argument, an index of what it defines or a name in its `where`, everywhere
// in it; as the variable of a binder or a lambda, as far as that reaches.
function local(e, name, at) {
  const mine = (text) => { const h = /^[^=]*?[(\[]([^)\]]*)[)\]]\s*=(?!=)/.exec(text); return h && new RegExp(`(^|,)\\s*${name}\\s*(:|,|$)`).test(h[1]); };
  if (mine(e)) return true;
  // lin(n, m) ? W[m, n], b[m] = ...: its arguments and the weights it declares
  if (LAYER.test(e) && new RegExp(`[(,?]\\s*${name}\\s*[[:,)=]`).test(e.slice(0, e.indexOf("=") + 1))) return true;
  const where = e.search(/\bwhere\b/);
  if (where >= 0 && new RegExp(`(\\bwhere|\\n|,)\\s*${name}\\s*([(\\[][^)\\]]*[)\\]])?\\s*=(?!=)`).test(e.slice(where))) return true;
  const before = reach(e, at);
  return !!mine(before.head) || new RegExp(`[[,]\\s*${name}\\s*[:~]|[\\\\λ][^.]*\\b${name}\\b[^.]*\\.|(\\b(sum|prod|min|max|softmin|softmax|int|all|any)|[+*_^%])\\[([^\\]]*,)?\\s*${name}\\s*[,\\]]`).test(before.text);
}

const LAYER = new RegExp(`^(${NAME})\\s*(\\([^)]*\\))?\\s*\\?`);         // lin(n, m) ? W[m, n] = ...

// what is written of each name, comments left out: Map name -> [definition]
function definedIn(source) {
  const defs = new Map();
  for (const e of entries(source)) {
    const layer = LAYER.exec(e);
    for (const n of layer ? [layer[1]] : names(e)) defs.set(n, [...(defs.get(n) || []), e.replace(/--.*/g, "")]);
  }
  return defs;
}

// The names `targets` need: onName(name, its definitions, all of them) is
// called once for each and says what else to follow.
function follow(source, targets, onName) {
  const defs = definedIn(source), todo = [...targets], seen = new Set();
  while (todo.length) {
    const n = todo.pop();
    if (seen.has(n) || !defs.has(n)) continue;
    seen.add(n);
    todo.push(...onName(n, defs.get(n), defs));
  }
}

// the names a definition mentions that are not its own
const mentions = (e) => [...e.matchAll(new RegExp(`(?<![A-Za-z0-9_])${NAME}`, "g"))].filter((m) => !local(e, m[0], m.index)).map((m) => m[0]);

// the name a definition or a directive (f via ...) is about
const owner = (e) => (new RegExp(`^${NAME}`).exec(e) || [])[0];

// A selection taken apart: {binds, body}, binds being the text in its bracket
// or null for `@ body`; null for what is none.
function chooser(e) {
  const m = new RegExp(`^${NAME}\\s*=(?!=)([\\s(]*)(?:@[+-]?|arg(?:min|max)\\b|(?:min|max)(?=\\s*\\[))[ \\t]*`).exec(e);
  if (!m) return null;
  let at = m[0].length, binds = null;
  if (e[at] === "[") {
    let depth = 0, close = at;
    for (; close < e.length; close += 1) {
      if ("([".includes(e[close])) depth += 1;
      else if (")]".includes(e[close])) { depth -= 1; if (depth === 0) break; }
    }
    binds = e.slice(at + 1, close);
    at = close + 1;
  }
  let body = e.slice(at).trimEnd();
  // `(@[w: R] ...)`: the parentheses around the whole of it
  for (const c of m[1]) if (c === "(") body = body.replace(/\)(?=\s*(\n\s*where\b[^]*)?$)/, "");
  return { binds, body };
}

// Does it leave every network as it is? `@[z: R]` solves for z and nothing
// else, `@[net]` for a network's weights, `@` for all that its body reads.
const leavesNets = (c) => c.binds !== null && outside(c.binds, ",").every((b) => new RegExp(`^\\s*${NAME}\\s*[:<>=]`).test(b));

const anyWord = (e) => e.match(new RegExp(NAME, "g")) || [];

// every name `targets` could come to, by any word of what defines them
function reached(defs, targets, words = anyWord) {
  const seen = new Set(), todo = [...targets];
  while (todo.length) {
    const n = todo.pop();
    if (seen.has(n) || !defs.has(n)) continue;
    seen.add(n);
    for (const e of defs.get(n)) todo.push(...words(e));
  }
  return [...seen];
}

// The names among those that hold weights: `net = lin(1, 4)`, and not lin, nor
// a function or a solve. More than are read, perhaps, and never fewer: it
// says which fits to run, not whose verdict counts.
function networks(defs, targets, words = anyWord) {
  const layered = (n) => reached(defs, [n], words).some((m) => LAYER.test(defs.get(m)[0]));
  return reached(defs, targets, words).filter((n) => !targets.includes(n) &&
    !defs.get(n).some((e) => LAYER.test(e) || chooser(e) || new RegExp(`^${NAME}\\s*\\(`).test(e)) && layered(n));
}

// The networks that fit n writes the weights of, by the names it gives, each
// as those it is made of: with `net = l1 >> l2` they are l1 and l2.
function fitted(defs, n) {
  const c = defs.has(n) && defs.get(n).map(chooser).find(Boolean);
  const chosen = c && c.binds !== null ? outside(c.binds, ",").map((b) => b.trim()).filter((b) => BARE.test(b)) : null;
  const all = chosen ? [...new Set([...chosen, ...networks(defs, chosen, mentions)])] : networks(defs, [n], mentions);
  return all.filter((x) => !networks(defs, [x], mentions).length);
}

// The networks that solve n trains beside its own, by a choice inside its body:
// `disc` of `@[gen] ^[disc] ...`.
function playersIn(defs, n, all) {
  const out = new Set();
  const choice = /(?:@[+-]?|\^(?=\s*\[)|\barg(?:min|max)\b|\b(?:min|max)(?=\s*\[))\s*(\[[^\]]*\])/g;
  for (const m of reached(defs, [n], mentions)) {
    if (m !== n && all.has(m)) continue;                    // a solve of its own
    for (const e of defs.get(m)) for (const [, binds] of e.matchAll(choice)) {
      const own = anyWord(binds).filter((b) => defs.has(b));
      for (const x of [...own, ...networks(defs, own, mentions)]) out.add(x);
    }
  }
  return out;
}

// The module computes a target where it is written, with the weights of the
// fits above it. A notebook asks for it after every cell above, so what
// changes no weight is put below what does. The fits keep the page's order.
function inOrder(source, targets) {
  const defs = definedIn(spelt(source));
  if (![...defs.values()].some((own) => LAYER.test(own[0]))) return source;
  const solve = new Map([...defs].map(([n, own]) => [n, own.map(chooser).find(Boolean)]).filter(([, c]) => c));
  const fits = [...solve].filter(([, c]) => !leavesNets(c)).map(([n]) => n), read = new Set(reached(defs, fits));
  const late = new Set([...targets.map(spelt).filter((n) => !solve.has(n)), ...[...solve.keys()].filter((n) => !fits.includes(n) && !read.has(n))]);
  const all = entries(source), last = (e) => late.has(owner(spelt(e)));
  return `${[...all.filter((e) => !last(e)), ...all.filter(last)].join("\n")}\n`;
}

// In sel a dot between two names is a product: with h = @[w: R] ..., h.w is
// h times w, and h alone is w's value, so it comes to w squared. Read as "the
// w of h", as :data and :compare read it, that is a wrong number, so where
// `targets` need such an expression the notebook says so and shows nothing.
// These are the dotted names they need, [{sel, path}]; which of them name an
// unknown is for refusal() to say.
function dotted(source, targets) {
  const out = [], told = unknownsOf(source);
  follow(source, targets, (n, own, defs) => {
    const next = [], mine = told.get(n) || [];
    for (const e of own) {
      for (const m of e.matchAll(new RegExp(`(?<![A-Za-z0-9_\\\\λ])(${NAME})(?=\\.(${NAME}(?:\\.${NAME})*))`, "g"))) {
        if (defs.has(m[1]) && !mine.includes(m[1]) && !local(e, m[1], m.index)) out.push({ sel: m[1], path: m[2] });
      }
      for (const [w] of e.matchAll(new RegExp(NAME, "g"))) {
        next.push(w);
        for (const [s, u] of told) if (u.includes(w)) next.push(s);      // an unknown named alone
      }
    }
    return next;
  });
  return out;
}

const named = (list, path) => (list || []).find((n) => path === n || path.startsWith(`${n}.`));
const refusal = (sel, w) => `${sel}.${w} inside an expression is not the ${w} that ${sel} solved for: in sel a dot between two names is a product. ` +
  `Put  :data q = ${sel}.${w}  in a cell above and use q. If the product is meant, write  ${sel} . ${w}  with spaces.`;

const unfitted = (n, nets) => {
  const list = nets.join(" and "), one = nets.length === 1;
  return `${n} reads ${list}, which no fit above it has trained: fit ${list} above ${n} first, ` +
    `with a solve that reads no other unfitted network. Here ${n} would solve for ${one ? "it" : "them"} too, and the result would be thrown away.`;
};

// Refuse on what the text alone tells: "" when it tells of none.
function misread(source, targets) {
  const text = spelt(source), told = unknownsOf(text);
  for (const { sel, path } of dotted(text, targets)) {
    const w = named(told.get(sel), path);
    if (w) return refusal(sel, w);
  }
  return "";
}

// Of the solves, those `target` names, directly or through a definition: Map
// solve -> status, with what those had read in turn (`done`), the ones that
// were solved well left out. The weights it reads are not told by name, so
// they are not here. Through a name in `held` it reads an earlier solve,
// unless the name has been defined anew since.
// own: solve -> its status, when short; unknowns: solve -> what it solves for.
function readBy(source, target, { own, unknowns, held, done }) {
  const out = new Map();
  follow(source, [target], (n, text, defs) => {
    const d = held.get(n), mine = new Set(unknowns.get(n)), next = [];
    if (own.has(n) && unknowns.has(n)) out.set(n, own.get(n));
    if (n !== target && done.has(n)) { done.get(n).forEach((status, s) => out.set(s, status)); return next; }
    if (d && text.length === 1 && text[0].trim() === spelt(d.text).replace(/--.*/g, "").trim()) {
      for (const [s, status] of d.short) out.set(s, status);
      return next;
    }
    for (const e of text) {
      for (const m of e.matchAll(new RegExp(`(?<![A-Za-z0-9_])(${NAME})((?:\\.${NAME})*)`, "g"))) {
        const [, first, path] = m;
        if (mine.has(first) || local(e, first, m.index)) continue;
        next.push(first);
        // an unknown named without its selection
        if (!path && !defs.has(first)) for (const [s, u] of unknowns) if (u.includes(first)) next.push(s);
      }
    }
    return next;
  });
  return out;
}

// sel2rtl's traces under the names sellab's :use gives them (_traces.py)
function bindTraces(files) {
  const read1 = files.map((z) => {
    if (!z._meta || !z._meta.text) throw new Error("it has no '_meta' entry (not a sel2rtl trace file)");
    const meta = JSON.parse(z._meta.text);
    return { z, meta, f: Number(meta.fraction), w: Number(meta.width) };
  }).sort((p, q) => p.f - q.f || p.w - q.w);
  const out = new Map();
  for (const { z, meta, f, w } of read1) {
    const alone = read1.filter((o) => o.f === f).length === 1;
    for (const r of meta.registers || Object.keys(z).filter((k) => k !== "_meta" && !k.startsWith("float."))) {
      if (!z[r]) continue;
      const a = { ...z[r], whole: false };
      out.set(`${r}_q${w - f}_${f}`, a);
      if (alone) out.set(`${r}${f}`, a);
      if (read1.length === 1) out.set(r, a);
      if (z[`float.${r}`] && !out.has(`float_${r}`)) out.set(`float_${r}`, z[`float.${r}`]);
    }
  }
  return out;
}

// ---- a notebook in a link: its cells, packed after the # ----

async function through(bytes, stream) {
  return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer());
}
export async function encode(cells) {
  const b = await through(new TextEncoder().encode(JSON.stringify(cells)), new CompressionStream("deflate-raw"));
  let s = "";
  for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192));
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
export async function decode(text) {
  const s = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  const cells = JSON.parse(new TextDecoder().decode(
    await through(Uint8Array.from(s, (c) => c.charCodeAt(0)), new DecompressionStream("deflate-raw"))));
  if (!Array.isArray(cells) || !cells.every((c) => typeof c === "string")) throw new Error("not a notebook");
  return cells;
}
