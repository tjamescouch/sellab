// The notebook page: the only file of it that touches the document.
// cells.mjs decides what a cell means, worker.mjs solves off this thread,
// figure.mjs and plots.mjs draw.
import { Notebook, split, parts, encode, decode } from "./cells.mjs";
import { drawFigure } from "./figure.mjs";
import { drawView, viewsFor, lineChart, fmt } from "./plots.mjs";

const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const PAUSE = 1400;             // between cells, when they are played: time to look

let labs = [];
let book = null;                // {nb, views: [{box, area, state, out, go}], lab, fig, original, title}
let next = 0;                   // the cell to run next
let busy = null;                // {stopped} while cells run
let worker = null, waiting = null, runs = 0;

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

// ---- solving ----

function startWorker() {
  worker = new Worker(new URL("./worker.mjs", import.meta.url), { type: "module" });
  worker.onmessage = (e) => {
    const w = waiting;
    if (!w || e.data.id !== w.id) return;
    if (e.data.progress) {
      const p = e.data.progress;
      if (!p.done) { w.said(`Solving ${p.target}: ${p.evals} evaluations, objective ${fmt(p.objective)}`); return; }
      w.got.set(p.result.name, { ...p.result, data: p.value,
                                 params: (p.result.params || []).map((q, k) => ({ ...q, data: p.params[k] || new Float64Array(0) })) });
      return;
    }
    waiting = null;
    const r = JSON.parse(e.data.json);
    if (!r.ok) { w.done({ ok: false, message: r.message }); return; }
    r.results.forEach((q, k) => { if (!w.got.has(q.name)) w.got.set(q.name, { ...q, data: e.data.arrays[k], params: [] }); });
    ranOn = r.backend;
    w.done({ ok: true, get: (n) => w.got.get(n), all: w.got });
  };
  worker.onerror = (e) => {
    if (waiting) waiting.done({ ok: false, message: `the solver failed: ${e.message || "see the console"}` });
    waiting = null;
  };
}

let ranOn = "";                 // the backend the last solve names
let saying = () => {};
const exec = (source, targets) => new Promise((done) => {
  runs += 1;
  waiting = { id: runs, got: new Map(), done, said: (t) => saying(t) };
  worker.postMessage({ id: runs, source, target: targets.join(", "), backend: $("backend").value });
});

function stop() {
  if (!busy) return;
  busy.stopped = true;
  worker.terminate();
  startWorker();
  if (busy.wake) busy.wake();
  if (waiting) { const w = waiting; waiting = null; w.done({ ok: false, message: "Stopped." }); }
}

// ---- a notebook on the page ----

async function show({ cells, title, about, lab = null, fig = "", original = null }) {
  stop();
  const base = lab ? `../../courses/${lab.lab}/` : null;
  const nb = new Notebook(cells, {
    traces: lab ? lab.traces : [],
    exec,
    fetchFile: async (path) => {
      if (!base) return null;
      const url = new URL(base + path, location.href), root = new URL(base, location.href);
      if (!url.href.startsWith(root.href)) return null;       // a notebook reads its own lab's files
      const got = await fetch(url).catch(() => null);
      return got && got.ok ? got.arrayBuffer() : null;
    },
  });
  book = { nb, views: [], lab, fig, original: original || cells };
  next = 0;
  $("title").textContent = title;
  $("about").textContent = about;
  $("lab").value = lab ? `${lab.lab}#${fig}` : "";
  $("cells").replaceChildren();
  nb.cells.forEach((_, k) => insert(k));
  number();
  await remember();
}

const lines = (text) => text.split("\n").length;

// put the view of cell k in its place
function insert(k) {
  const box = el("section", "cell"), top = el("div", "top");
  const n = el("span", "n"), go = el("button", "", "Run"), add = el("button", "", "Add below"), drop = el("button", "", "Delete");
  top.append(n, go, add, drop);
  const area = el("textarea");
  area.spellcheck = false;
  area.autocapitalize = "off";
  area.value = book.nb.cells[k].text;
  area.rows = Math.min(24, Math.max(1, lines(area.value)));
  const state = el("div", "state"), out = el("div", "out");
  box.append(top, area, state, out);
  const v = { box, area, state, out, n, go, add, drop, ran: false };
  const at = () => book.views.indexOf(v);
  go.addEventListener("click", () => runCells(at(), at() + 1));
  add.addEventListener("click", () => {
    const i = at() + 1;
    book.nb.cells.splice(i, 0, { text: "", effect: null });
    book.nb.forget(i);
    insert(i);
    book.views[i].area.focus();
    changed(i);
  });
  drop.addEventListener("click", () => {
    const i = at();
    book.nb.cells.splice(i, 1);
    book.nb.forget(i);
    book.views.splice(i, 1);
    box.remove();
    if (next > i) next -= 1;
    changed(i);
    const near = book.views[Math.min(i, book.views.length - 1)];
    if (near) near.area.focus();
  });
  area.addEventListener("input", () => {
    area.rows = Math.min(24, Math.max(1, lines(area.value)));
    book.nb.edit(at(), area.value);
    changed(at());
  });
  area.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" || !(e.ctrlKey || e.metaKey || e.shiftKey)) return;
    e.preventDefault();
    const i = at();
    runCells(i, i + 1);
    if (e.shiftKey && book.views[i + 1]) book.views[i + 1].area.focus();
  });
  const after = book.views[k];
  if (after) $("cells").insertBefore(box, after.box); else $("cells").append(box);
  book.views.splice(k, 0, v);
}

// cell k was changed: what it and the later ones show was made from the old text
function changed(k) {
  book.views.slice(k).forEach((v) => {
    if (!v.ran) return;
    v.box.classList.add("old");
    v.state.textContent = "Out of date: run it again.";
  });
  next = Math.min(next, k);
  number();
  remember();
}

function number() {
  const n = book ? book.views.length : 0;
  if (book) {
    book.views.forEach((v, k) => {
      v.n.textContent = `Cell ${k + 1}`;
      v.area.setAttribute("aria-label", `Cell ${k + 1}, sel. Control Enter runs it.`);
      v.go.setAttribute("aria-label", `Run cell ${k + 1}`);
      v.add.setAttribute("aria-label", `Add a cell below cell ${k + 1}`);
      v.drop.setAttribute("aria-label", `Delete cell ${k + 1}`);
      v.go.disabled = v.add.disabled = v.drop.disabled = !!busy;
      v.area.readOnly = !!busy;
      v.box.classList.toggle("now", busy ? busy.at === k : k === next);
      if (v.box.classList.contains("now")) v.box.setAttribute("aria-current", "step"); else v.box.removeAttribute("aria-current");
    });
  }
  $("step").disabled = !n || !!busy || next >= n;
  $("play").disabled = !n || (!busy && next >= n);
  $("play").textContent = busy ? "Stop" : next === 0 ? "Play all" : "Play the rest";
  $("again").disabled = !n || !!busy || next === 0;
  $("link").disabled = !n;
  $("where").textContent = !n ? "" : busy ? `Cell ${busy.at + 1} of ${n}` : next >= n ? n === 1 ? "The cell has run" : `All ${n} cells run` : `Next: cell ${next + 1} of ${n}`;
}

// ---- running ----

function card(v) {
  const c = el("div", "card"), h = el("h3", "", v.name), views = viewsFor(v.shape, v.data.length), holder = el("div");
  const size = v.shape.length ? v.shape.join(" × ") : "one number";
  h.append(el("span", "", size));
  if (v.status && v.status !== "evaluated") {
    h.append(el("span", v.status === "not converged" || /fail/.test(v.status) ? "bad" : "", v.status));
  }
  c.append(h);
  const pick = el("div", "views");
  const draw = (name) => {
    holder.replaceChildren();
    drawView(holder, name, v.data, v.shape, v.name);
    for (const b of pick.children) b.setAttribute("aria-pressed", String(b.textContent === name));
  };
  if (views.length > 1) {
    for (const name of views) {
      const b = el("button", "", name);
      b.addEventListener("click", () => draw(name));
      pick.append(b);
    }
    c.append(pick);
  }
  c.append(holder);
  return { c, draw: () => draw(views[0]) };
}

function hooksFor(v) {
  return {
    stopped: () => busy && busy.stopped,
    note: (text) => v.out.append(el("div", "note", text)),
    figure: (f) => drawFigure(v.out, f),
    values: (list) => {
      const row = el("div", "cards");
      v.out.append(row);
      for (const r of list) {
        // a selection's numbers are its unknowns
        const made = r.kind === "selection" && r.params.length
          ? r.params.map((p) => ({ name: `${r.name}.${p.name}`, shape: p.shape, data: p.data, status: r.status })) : [r];
        for (const m of made) { const k = card(m); row.append(k.c); k.draw(); }
      }
    },
    compare: ({ a, b, shape, x, y, d }) => {
      const row = el("div", "cards");
      v.out.append(row);
      if (shape.length === 1) {
        for (const [name, series] of [[`${a} and ${b}`, [{ name: a, y: x }, { name: b, y }]], [`${a} less ${b}`, [{ name: "difference", y: d }]]]) {
          const c = el("div", "card");
          c.append(el("h3", "", name));
          row.append(c);
          lineChart(c, series);
        }
        return;
      }
      for (const [name, data] of [[a, x], [b, y], [`${a} less ${b}`, d]]) { const k = card({ name, shape, data }); row.append(k.c); k.draw(); }
    },
  };
}

// Run cells from..to, one after another. `slow` leaves time to look between them.
async function runCells(from, to, slow = false) {
  if (busy || !book) return;
  const mine = book, run = { stopped: false, at: from };
  busy = run;
  for (let k = from; k < to && !run.stopped; k += 1) {
    const v = mine.views[k];
    run.at = k;
    number();
    v.out.replaceChildren();
    v.box.classList.remove("old");
    v.ran = true;
    if (slow) v.box.scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : "smooth" });
    const t0 = performance.now();
    let what = "Running";
    const tick = () => { v.state.textContent = `${what}, ${((performance.now() - t0) / 1000).toFixed(1)} s. Esc stops it.`; };
    saying = (t) => { what = t; };
    const timer = setInterval(tick, 250);
    tick();
    let bad = "";
    ranOn = "";
    try {
      if (mine.nb.cells[k].text.trim()) await mine.nb.run(k, hooksFor(v));
    } catch (e) {
      bad = String(e.message || e);
    }
    clearInterval(timer);
    if (run.stopped) { v.state.textContent = "Stopped."; v.box.classList.add("old"); break; }
    if (bad) v.out.append(el("div", "message", bad));
    v.state.textContent = bad ? "This cell could not be run." : `Done in ${((performance.now() - t0) / 1000).toFixed(1)} s${ranOn ? ` on ${ranOn}` : ""}.`;
    // running a cell further down says nothing of the ones between
    if (k === next) next = k + 1;
    // what it drew last is at its foot
    if (slow && v.box.offsetHeight > window.innerHeight - 80) v.box.scrollIntoView({ block: "end", behavior: calm.matches ? "auto" : "smooth" });
    if (slow && k + 1 < to) await new Promise((done) => { run.wake = done; setTimeout(done, PAUSE); });
  }
  if (busy === run) busy = null;
  if (book === mine) { number(); await remember(); }
}

// ---- the address: the notebook, and the cell it has come to ----

async function address() {
  const p = new URLSearchParams(), now = book.nb.cells.map((c) => c.text);
  if (book.lab) { p.set("lab", book.lab.lab); p.set("fig", book.fig); }
  if (!book.lab || now.join("\0") !== book.original.join("\0")) p.set("cells", await encode(now));
  if (next > 0) p.set("at", String(next));
  return `#${p}`;
}
let ours = location.hash, turn = 0;
async function remember() {
  const mine = turn += 1, hash = await address();
  if (mine !== turn) return;
  ours = hash;
  history.replaceState(null, "", hash);
}

async function fromAddress() {
  const p = new URLSearchParams(location.hash.slice(1)), at = Number(p.get("at")) || 0;
  const lab = labs.find((l) => l.lab === p.get("lab")) || null, packed = p.get("cells");
  let cells = null;
  if (packed) {
    try { cells = await decode(packed); } catch { fail("The notebook in this link is damaged: it may have been cut short when it was copied."); return; }
  }
  if (lab) await openLab(lab, p.get("fig") || lab.sections[0], cells);
  else if (p.get("lab")) { fail(`There is no lab called ${p.get("lab")} here. The list has those there are.`); return; }
  else if (cells) await show({ cells, title: "A shared notebook", about: "It came with the link. Nothing has been run yet." });
  if (at > 0 && book && at <= book.views.length) {
    const b = el("button", "", `Run to cell ${at}, where this link was made`);
    b.addEventListener("click", () => { b.remove(); runCells(0, at); });
    $("cells").prepend(b);
    b.style.marginBottom = "16px";
  }
}

function fail(text) {
  book = null;
  $("title").textContent = "This link could not be opened";
  $("about").textContent = text;
  $("cells").replaceChildren();
  number();
}

async function openLab(lab, fig, cells = null) {
  const got = await fetch(`../../courses/${lab.lab}/figures.txt`).catch(() => null);
  if (!got || !got.ok) { fail(`The recipes of ${lab.lab} could not be fetched.`); return; }
  const text = parts(await got.text())[fig];
  if (text === undefined) { fail(`${lab.lab} has no figure called ${fig}. It has ${lab.sections.join(", ")}.`); return; }
  const original = split(text);
  await show({ cells: cells || original, original, lab, fig, title: `${fig.replaceAll("_", " ")}`,
               about: `${lab.title}. ${cells ? "Changed from the course's own recipe. " : ""}It is solved here by sel2metal, not by the solver that printed the lab, so a search can end in another valley.` });
}

$("lab").addEventListener("change", () => {
  const [name, fig] = $("lab").value.split("#"), lab = labs.find((l) => l.lab === name);
  if (lab) openLab(lab, fig);
});
$("file").addEventListener("change", async () => {
  const f = $("file").files[0];
  if (!f) return;
  const all = parts(await f.text()), cells = Object.values(all).flatMap(split);
  $("file").value = "";
  await show({ cells: cells.length ? cells : [""], title: f.name, about: "Opened from this computer. It is kept in the address, not on a server." });
});
$("blank").addEventListener("click", async () => {
  await show({ cells: [""], title: "New notebook", about: "Write sel in the cell. Control Enter runs it; Shift Enter runs it and goes on to the next." });
  book.views[0].area.focus();
});
$("step").addEventListener("click", async () => {
  const k = next;
  book.views[k].box.scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : "smooth" });
  await runCells(k, k + 1);
  if (!$("step").disabled) $("step").focus({ preventScroll: true });
});
$("play").addEventListener("click", () => { if (busy) stop(); else runCells(next, book.views.length, true); });
$("again").addEventListener("click", () => {
  next = 0;
  for (const v of book.views) { v.out.replaceChildren(); v.state.textContent = ""; v.ran = false; v.box.classList.remove("old"); }
  number();
  remember();
  window.scrollTo({ top: 0, behavior: calm.matches ? "auto" : "smooth" });
  $("step").focus({ preventScroll: true });
});
$("link").addEventListener("click", async () => {
  await remember();
  try { await navigator.clipboard.writeText(location.href); $("where").textContent = "Link copied"; }
  catch { $("where").textContent = "The browser did not allow copying: the link is in the address bar"; }
});
// what is drawn stays, each cell saying where it ran; the next run is all on
// the backend chosen
$("backend").addEventListener("change", () => { if (book) book.nb.sampled.clear(); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && busy) { e.preventDefault(); stop(); } });
window.addEventListener("hashchange", () => { if (location.hash !== ours) fromAddress(); });

startWorker();
try {
  labs = await (await fetch("./courses.json")).json();
  $("lab").options[0].textContent = "choose one…";
  for (const l of labs) {
    const g = el("optgroup");
    g.label = l.title;
    for (const s of l.sections) { const o = el("option", "", s.replaceAll("_", " ")); o.value = `${l.lab}#${s}`; g.append(o); }
    $("lab").append(g);
  }
  $("lab").disabled = false;
} catch {
  $("lab").options[0].textContent = "the list could not be loaded";
}
await fromAddress();
document.body.dataset.ready = "1";
