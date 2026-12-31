// What the page opens on: one regression, already filled in and solved, for
// someone who has never seen sel. The formula comes first (TeX, set as
// MathML, which browsers draw themselves), then the same thing in sel, then
// the picture. The sel can be edited and run again.
//
// Nothing here touches the document, so Node can check it. repl.mjs builds
// the card.

const DATA = `hours = [1, 2, 3, 4, 5, 6, 7, 8]
score = [44, 52, 55, 64, 67, 76, 79, 35]`;

// the formula's pieces; `tex` and `math` say the same thing
const HEAD_TEX = (unknowns) => `\\text{fit}=\\underset{${unknowns}\\,\\in\\,\\mathbb{R}}{\\arg\\min}\\ \\sum_i`;
const HEAD_MATH = (names) =>
  `<mi>fit</mi><mo>=</mo><munder><mrow><mi>arg</mi><mspace width="0.17em"/><mi>min</mi></mrow><mrow>` +
  `${names.map((n) => `<mi>${n}</mi>`).join("<mo>,</mo>")}<mo>∈</mo><mi>ℝ</mi></mrow></munder>` +
  `<mspace width="0.3em"/><munder><mo>∑</mo><mi>i</mi></munder>`;
const HOURS = "<msub><mi>hours</mi><mi>i</mi></msub>", SCORE = "<msub><mi>score</mi><mi>i</mi></msub>";
const GAP = '<mspace width="0.17em"/>';
const LINE = `<mi>w</mi>${GAP}${HOURS}<mo>+</mo><mi>b</mi><mo>−</mo>${SCORE}`;
const SQUARE = (inner) => `<msup><mrow><mo>(</mo>${inner}<mo>)</mo></mrow><mn>2</mn></msup>`;

export const VARIANTS = [
  {
    name: "Straight line",
    fit: "fit = @[w: R, b: R] +[i] (w hours[i] + b - score[i])^2",
    says: "The line that makes the squared misses as small as possible. One student studied 8 hours and scored 35, " +
          "and that one point drags the whole line down.",
    tex: `${HEAD_TEX("w,\\,b")}\\big(w\\,\\text{hours}_i+b-\\text{score}_i\\big)^2`,
    math: HEAD_MATH(["w", "b"]) + SQUARE(LINE),
  },
  {
    name: "Ignore the odd one out",
    fit: "fit = @[w: R, b: R] +[i] sqrt(1 + (w hours[i] + b - score[i])^2)",
    says: "Still a straight line, but a big miss now counts by its size instead of its square. " +
          "The odd point loses its pull, and the line follows everyone else.",
    tex: `${HEAD_TEX("w,\\,b")}\\sqrt{1+\\big(w\\,\\text{hours}_i+b-\\text{score}_i\\big)^2}`,
    math: `${HEAD_MATH(["w", "b"])}<msqrt><mn>1</mn><mo>+</mo>${SQUARE(LINE)}</msqrt>`,
  },
  {
    name: "Let it bend",
    fit: "fit = @[a: R, w: R, b: R] +[i] (a hours[i]^2 + w hours[i] + b - score[i])^2",
    says: "One more unknown, a, lets the line curve. It bends to chase the odd point, " +
          "which is a good reason to be careful with extra unknowns.",
    tex: `${HEAD_TEX("a,\\,w,\\,b")}\\big(a\\,\\text{hours}_i^2+w\\,\\text{hours}_i+b-\\text{score}_i\\big)^2`,
    math: HEAD_MATH(["a", "w", "b"]) +
          SQUARE(`<mi>a</mi>${GAP}<msubsup><mi>hours</mi><mi>i</mi><mn>2</mn></msubsup><mo>+</mo>${LINE}`),
  },
];

export const mathml = (v) =>
  `<math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><semantics><mrow>${v.math}</mrow>` +
  `<annotation encoding="application/x-tex">${v.tex}</annotation></semantics></math>`;

export const program = (v) => `${DATA}\n\n${v.fit}`;

const squeeze = (s) => s.replace(/--[^\n]*/g, "").replace(/\s+/g, "");
const fitLine = (text) => (/^fit\s*=[^\n]*(?:\n[ \t]+[^\n]*)*/m.exec(text) || [""])[0];

// The variant whose formula says what this program's fit says, or null:
// the numbers may change under a formula, the model may not.
export function variantOf(text) {
  const fit = squeeze(fitLine(text));
  return VARIANTS.find((v) => squeeze(v.fit) === fit) || null;
}

// The same program with another variant's fit: the reader's own numbers stay.
export function withVariant(text, v) {
  const old = fitLine(text);
  return old ? text.replace(old, () => v.fit) : program(v);
}

// What a beginner's slip looks like to the solver is not always what it was,
// so the two likeliest are named here. "" when neither is there.
export function slip(text) {
  const lines = text.split("\n").map((l) => l.replace(/--.*/, ""));
  for (const line of lines) {
    const def = /^(hours|score)\s*=/.exec(line);
    if (def && (line.split("[").length !== 2 || line.split("]").length !== 2 || !/\]\s*$/.test(line))) {
      return `${def[1]} needs its numbers between [ and ], separated by commas.`;
    }
  }
  const count = (name) => {
    const m = new RegExp(`^${name}\\s*=\\s*\\[([^\\[\\]]*)\\]\\s*$`, "m").exec(text);
    return m ? m[1].split(",").filter((x) => x.trim()).length : null;
  };
  const h = count("hours"), s = count("score");
  if (h !== null && s !== null && h !== s) {
    return `hours has ${h} numbers and score has ${s}. Each student needs one of each.`;
  }
  return "";
}

// sel lines that sample the fitted curve, so that it can be drawn whatever
// the model has become: what stands before "- score[i]" in the fit, read
// along the hours. null when the fit is no longer of that shape.
export const CURVE = { x: "fig0_x", y: "fig0_y" };
export function curveLines(text) {
  const fit = fitLine(text), end = /-\s*score\s*\[\s*i\s*\]/.exec(fit);
  if (!end) return null;
  let depth = 0, at = end.index - 1;
  for (; at >= 0; at -= 1) {
    if (")]".includes(fit[at])) depth += 1;
    else if ("([".includes(fit[at])) { if (depth === 0) break; depth -= 1; }
  }
  if (at < 0) return null;
  const model = fit.slice(at + 1, end.index).trim().replace(/hours\s*\[\s*i\s*\]/g, `${CURVE.x}[k_]`);
  if (!model || /(?<![A-Za-z0-9_])i(?![A-Za-z0-9_])/.test(model)) return null;
  return `${CURVE.x}[k_: 0..100] = (min[i] hours[i]) + ((max[i] hours[i]) - (min[i] hours[i])) k_ / 100\n` +
         `${CURVE.y}[k_: 0..100] = (${model})\n`;
}

const short = (v) => String(Number(v.toPrecision(3)));

// The answer in words, from the solved unknowns {name: number}.
export function answer(unknowns, variant) {
  const { w, b } = unknowns;
  if (variant && !("a" in unknowns) && Number.isFinite(w) && Number.isFinite(b)) {
    return `score ≈ ${short(w)} × hours ${b < 0 ? "−" : "+"} ${short(Math.abs(b))}. ` +
           `On this line, each extra hour goes with ${short(Math.abs(w))} ${w < 0 ? "fewer" : "more"} points.`;
  }
  return Object.entries(unknowns).map(([n, v]) => `${n} = ${short(v)}`).join(",  ");
}
