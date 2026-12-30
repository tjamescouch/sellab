// A notebook of sel, with no page in it: how a text divides into cells, and
// what running one of them means. Nothing here touches a document, so Node
// can check it (tests/test_notebook.py). notebook.mjs is the page.
//
// There is no hidden state. What a cell sees is the text of the cells above
// it, so running the third cell after editing the first gives what running
// all three from the top would.
import { Session, definitions } from "./session.mjs";
import { entries, play, sections, unknownsOf } from "./figure-script.mjs";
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
// is this status a warning?
export const unsolved = (status) => !!status && !SOLVED.has(status) && status !== NO_VERDICT;

// What the reader is told of the solves behind a picture: "" when all is well.
// short: Map selection -> status, those SOLVED left out.
function remark(short) {
  const all = [...short], bad = all.filter(([, s]) => unsolved(s)), open = all.filter(([, s]) => !unsolved(s));
  return [
    bad.length && `NOT CONVERGED: ${bad.map(([n, s]) => (s === "not converged" ? n : `${n} (${s})`)).join(", ")}. What is made from it is where the search stopped, not a solution.`,
    open.length && `No convergence verdict (fixed budget): ${open.map(([n]) => n).join(", ")}.`,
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
    const message = misread(source, targets);
    if (message) return { ok: false, message };
    const r = await this.sample(source, targets);
    return r.ok ? { ...r, short: behind(source, targets, r.short, held) } : r;
  }

  async sample(source, targets) {
    const key = (n) => {
      const own = source.match(new RegExp(`^${n}(\\[[^\\]]*\\])? = .*(\\n[ \\t].*)*`, "m"));
      const program = source.replace(/^fig\d+_\w+(\[[^\]]*\])? = .*(\n[ \t].*)*\n?/gm, "");
      return own ? `${own[0]}\n${program}` : null;
    };
    const have = new Map(), left = [], short = new Map();
    for (const n of targets) {
      const k = /^fig\d+_\w+$/.test(n) ? key(n) : null;
      if (k && this.sampled.has(k)) {
        const g = this.sampled.get(k);
        have.set(n, g.value);
        g.short.forEach(([s, status]) => short.set(s, status));
      } else left.push(n);
    }
    if (left.length === 0) return { ok: true, short, get: (n) => have.get(n) };
    const r = await this.solve(source, left);
    if (!r.ok) return r;
    const now = [...(r.all || new Map())].map(([n, g]) => [n, judged(g).status]).filter(([, s]) => s && !SOLVED.has(s));
    now.forEach(([n, status]) => short.set(n, status));
    if (this.sampled.size > 200) this.sampled.clear();
    for (const n of left) {
      const k = /^fig\d+_\w+$/.test(n) ? key(n) : null;
      if (k && r.get(n)) this.sampled.set(k, { value: judged(r.get(n)), short: now });
    }
    return { ok: true, short, get: (n) => have.get(n) || judged(r.get(n)) };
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
      for (const e of entries(r.script)) if (bare(e)) solved.push(e.trim());
    }
    // sel may use a name before the line that defines it, so what only the
    // cells below define is given too
    const above = new Set([...session.names(), ...session.entries.flatMap((e) => e.functions), ...names(script)]);
    for (const cell of this.cells.slice(k + 1)) {
      for (const e of entries(cell.text)) {
        if (!isDefinition(e) || NPZ.test(e)) continue;
        const own = names(e);
        if (own.length ? own.every((n) => !above.has(n)) : !above.has(e.split(/\s/)[0])) session.addProgram(e);
      }
    }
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
      this.say(got.map((d) => `${d.text.split(/\s*=/)[0]} is read from the solve.`), hooks);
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
    const left = new Map(), found = new Map();      // name -> its selection; selection -> short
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
      text: e.text, names: e.values, short: new Map(e.values.flatMap((n) => [...(found.get(left.get(n)) || [])])) }));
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
    this.warn(new Map([...r.short].filter(([n]) => !targets.includes(n))), hooks);
  }

  async compare(session, list, a, b, hooks, held) {
    take(session, list.filter(isDefinition));
    // a side that is one solve's unknown and nothing else is that tensor, as
    // at the prompt; anything more is an expression
    const source = session.source(), solves = selectionsOf(source), sides = [["cmp_a", a], ["cmp_b", b]].map(([name, text]) => {
      const [sel, ...path] = spelt(text).split("."), one = path.length && (solves.get(sel) || []).includes(path[0]);
      return one ? { target: sel, pick: (g) => g.params.find((p) => p.name === path.join(".")) }
        : { target: name, line: `${name} = ${text}\n`, pick: (g) => g };
    });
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
    hooks.note(`${a} less ${b}: at most ${say(worst)}, RMS ${say(Math.sqrt(sum / n))}` +
               (n < d.length ? `, over the ${n} of ${d.length} entries that are finite.` : "."));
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

// Map selection -> its unknowns, for each `name = @[...]` of a program
function selectionsOf(source) {
  const out = new Map();
  for (const e of entries(spelt(source))) {
    const head = new RegExp(`^(${NAME})\\s*=\\s*(?:@[+-]?|argmin|argmax)\\s*\\[`).exec(e);
    if (!head) continue;
    let depth = 1, inner = "";
    for (let i = head[0].length; i < e.length; i += 1) {
      if ("([".includes(e[i])) depth += 1;
      else if (")]".includes(e[i])) depth -= 1;
      if (!depth) break;
      inner += depth === 1 ? e[i] : " ";
    }
    out.set(head[1], [...inner.matchAll(new RegExp(`(?:^|,)\\s*(${NAME})\\s*:`, "g"))].map((m) => m[1]));
  }
  return out;
}

// Does the definition `e` give `name` a meaning of its own at `at`? As an
// argument, an index of what it defines or a name in its `where`, everywhere
// in it; as the variable of a binder or a lambda, from there on.
function local(e, name, at) {
  const head = new RegExp(`^${NAME}\\s*[(\\[]([^)\\]]*)[)\\]]\\s*=(?!=)`).exec(e);
  if (head && new RegExp(`(^|,)\\s*${name}\\s*(:|,|$)`).test(head[1])) return true;
  const where = e.search(/\bwhere\b/);
  if (where >= 0 && new RegExp(`(\\bwhere|\\n|,)\\s*${name}\\s*([(\\[][^)\\]]*[)\\]])?\\s*=(?!=)`).test(e.slice(where))) return true;
  return new RegExp(`[[,]\\s*${name}\\s*:|[\\\\λ][^.]*\\b${name}\\b[^.]*\\.|(\\b(sum|prod|min|max|softmin|softmax|int|all|any)|[+*_^%])\\[([^\\]]*,)?\\s*${name}\\s*[,\\]]`).test(e.slice(0, at));
}

// In sel a dot between two names is a product: with h = @[w: R] ..., h.w is
// h times w, and h alone is w's value, so it comes to w squared. Read as "the
// w of h", as :data and :compare read it, that is a wrong number, so where
// `targets` need such an expression the notebook says so and does not solve.
function misread(program, targets) {
  const source = spelt(program);
  const solves = selectionsOf(source), defs = new Map(), todo = [...targets], seen = new Set();
  if (![...solves].some(([s, u]) => u.some((n) => source.includes(`${s}.${n}`)))) return "";
  for (const e of entries(source)) for (const n of names(e)) defs.set(n, [...(defs.get(n) || []), e.replace(/--.*/g, "")]);
  while (todo.length) {
    const n = todo.pop();
    if (seen.has(n)) continue;
    seen.add(n);
    for (const e of defs.get(n) || []) {
      for (const m of e.matchAll(new RegExp(`(?<![A-Za-z0-9_\\\\λ])(${NAME})(?=\\.(${NAME}))`, "g"))) {
        if ((solves.get(m[1]) || []).includes(m[2]) && !local(e, m[1], m.index)) {
          const it = `${m[1]}.${m[2]}`;
          return `${it} inside an expression is not the ${m[2]} that ${m[1]} solved for: in sel a dot between two names is a product. ` +
            `Put  :data q = ${it}  in a cell above and use q. If the product is meant, write  ${m[1]} . ${m[2]}  with spaces.`;
        }
      }
      for (const [w] of e.matchAll(new RegExp(NAME, "g"))) {
        todo.push(w);
        for (const [s, u] of solves) if (u.includes(w)) todo.push(s);      // an unknown named alone
      }
    }
  }
  return "";
}

// Of the solves that were left short, those `targets` read: Map selection ->
// status. The module solves every selection that shares an unknown's name, so
// what it solved is more than what was read. Through a name in `held` they
// read an earlier solve, unless the name has been defined anew since.
function behind(source, targets, short, held) {
  const out = new Map();
  if (!short.size && ![...held.values()].some((d) => d.short.size)) return out;
  const defs = new Map(), todo = [...targets], seen = new Set(), unknowns = unknownsOf(source);
  // one whose unknowns could not be made out: too much said, not too little
  for (const [n, status] of short) if (!unknowns.has(n)) out.set(n, status);
  for (const e of entries(source)) for (const n of names(e)) defs.set(n, [...(defs.get(n) || []), e]);
  while (todo.length) {
    const n = todo.pop(), d = held.get(n);
    if (seen.has(n) || !defs.has(n)) continue;
    seen.add(n);
    if (short.has(n)) out.set(n, short.get(n));
    const own = defs.get(n), mine = new Set(unknowns.get(n));
    if (d && own.length === 1 && own[0].trim() === d.text.trim()) for (const [s, status] of d.short) out.set(s, status);
    else for (const [word1, first, path] of own.join("\n").replace(/--.*/g, "").matchAll(/([A-Za-z_][A-Za-z0-9_]*)((?:\.[A-Za-z_][A-Za-z0-9_]*)*)/g)) {
      todo.push(first);
      // an unknown named without its selection
      if (!path && !defs.has(word1) && !mine.has(word1)) for (const [s, u] of unknowns) if (u.includes(word1)) todo.push(s);
    }
  }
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
