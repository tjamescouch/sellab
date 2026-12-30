// numpy's .npz in the page: a zip of .npy arrays. read(buffer) gives
// {name: {shape, data}}; an array of text gives {text} instead.

async function inflate(bytes) {
  const s = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

function npy(bytes) {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (v.getUint32(0) !== 0x934e554d) throw new Error("not a .npy array");
  const long = v.getUint8(6) > 1, at = long ? 12 : 10;
  const size = long ? v.getUint32(8, true) : v.getUint16(8, true);
  const head = new TextDecoder("latin1").decode(bytes.subarray(at, at + size));
  const descr = /'descr':\s*'([^']+)'/.exec(head)[1];
  const fortran = /'fortran_order':\s*True/.test(head);
  const shape = /'shape':\s*\(([^)]*)\)/.exec(head)[1].split(",").map((s) => s.trim()).filter(Boolean).map(Number);
  const count = shape.reduce((a, b) => a * b, 1), from = at + size;
  const kind = descr[1], width = Number(descr.slice(2)), little = descr[0] !== ">";
  if (kind === "U") {
    let text = "";
    for (let k = 0; k < count * width; k += 1) {
      const c = v.getUint32(from + 4 * k, little);
      if (c) text += String.fromCodePoint(c);
    }
    return { shape, text };
  }
  const get = { f4: "getFloat32", f8: "getFloat64", i1: "getInt8", i2: "getInt16", i4: "getInt32", i8: "getBigInt64",
                u1: "getUint8", b1: "getUint8", u2: "getUint16", u4: "getUint32", u8: "getBigUint64" }[kind + width];
  if (!get) throw new Error(`numbers of type ${descr} are not read here`);
  const flat = new Float64Array(count);
  for (let k = 0; k < count; k += 1) flat[k] = Number(v[get](from + k * width, little));
  const whole = "iub".includes(kind);
  if (!fortran || shape.length < 2) return { shape, data: flat, whole };
  const data = new Float64Array(count), step = shape.map((_, a) => shape.slice(0, a).reduce((x, y) => x * y, 1));
  const ix = shape.map(() => 0);
  for (let k = 0; k < count; k += 1) {
    data[k] = flat[ix.reduce((s, i, a) => s + i * step[a], 0)];
    for (let a = shape.length - 1; a >= 0; a -= 1) { ix[a] += 1; if (ix[a] < shape[a]) break; ix[a] = 0; }
  }
  return { shape, data, whole };
}

export async function read(buffer) {
  const v = new DataView(buffer), bytes = new Uint8Array(buffer), out = {};
  // the directory is at the end, behind a comment of at most 64 KiB
  let end = buffer.byteLength - 22;
  while (end >= 0 && v.getUint32(end, true) !== 0x06054b50) end -= 1;
  if (end < 0) throw new Error("not a zip file");
  let at = v.getUint32(end + 16, true);
  for (let k = v.getUint16(end + 10, true); k > 0; k -= 1) {
    const method = v.getUint16(at + 10, true), packed = v.getUint32(at + 20, true);
    const nameSize = v.getUint16(at + 28, true), local = v.getUint32(at + 42, true);
    const name = new TextDecoder().decode(bytes.subarray(at + 46, at + 46 + nameSize));
    const from = local + 30 + v.getUint16(local + 26, true) + v.getUint16(local + 28, true);
    const raw = bytes.subarray(from, from + packed);
    if (method !== 0 && method !== 8) throw new Error(`${name} is packed in a way that is not read here`);
    if (name.endsWith(".npy")) out[name.slice(0, -4)] = npy((method === 8 ? await inflate(raw) : raw).slice());
    at += 46 + nameSize + v.getUint16(at + 30, true) + v.getUint16(at + 32, true);
  }
  return out;
}

// an array as a sel literal, to its last digit. A whole number alone stays
// whole: it may be a size.
export function literal({ data, shape, whole }) {
  if (shape.length === 0 && whole) return String(data[0]);
  const num = (v) => {
    if (Number.isNaN(v)) return "0/0";
    if (!Number.isFinite(v)) return v > 0 ? "1/0" : "-1/0";
    // the parser takes no number below the smallest normal one
    if (v !== 0 && Math.abs(v) < 2.3e-308) return `(${v * 1e100} * 1e-100)`;
    const s = String(v);
    return /[.e]/.test(s) ? s : `${s}.0`;
  };
  if (shape.length === 0) return num(data[0]);
  const part = (at, axis, stride) => {
    const step = stride / shape[axis], out = [];
    for (let k = 0; k < shape[axis]; k += 1) {
      out.push(axis === shape.length - 1 ? num(data[at + k]) : part(at + k * step, axis + 1, step));
    }
    return `[${out.join(axis === shape.length - 1 ? ", " : ",\n ")}]`;
  };
  return part(0, 0, data.length);
}
