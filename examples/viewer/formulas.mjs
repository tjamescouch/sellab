// The formula of each example in the menu, in TeX, shown above its sel.
//
// formulas/<name>.json is written by tools/make_formulas.py from sel's own
// reading of the program: { program, tex: [a, b], math: [a, b] }, where a is
// what the program selects (its argmins) and b is everything else it defines.
// `math` is the same TeX as MathML, which browsers draw themselves.

export async function formulaOf(name) {
  try {
    const got = await fetch(`./formulas/${encodeURIComponent(name)}.json`);
    return got.ok ? await got.json() : null;
  } catch { return null; }
}

// What a formula depends on: the program without its comments, spacing and
// solver settings (`x via ...`).
const gist = (text) => text.split("\n").map((l) => l.replace(/--.*$/, "").replace(/\s+/g, " ").trim())
  .filter((l) => l && !/^\w+ via /.test(l)).join("\n");

export const says = (formula, text) => gist(formula.program) === gist(text);

// A formula made smaller until it fits its box, but never too small to read:
// past that it scrolls.
export function fitFormula(box, least = 12) {
  const maths = [...box.querySelectorAll("math")];
  for (const m of maths) m.style.fontSize = "";
  const room = box.clientWidth;
  if (!room) return;
  const now = maths.map((m) => [m, m.getBoundingClientRect().width, parseFloat(getComputedStyle(m).fontSize)]);
  for (const [m, width, size] of now) {
    if (width > room) m.style.fontSize = `${Math.max(Math.min(least, size), Math.floor(size * room / width * 9.8) / 10)}px`;
  }
}
