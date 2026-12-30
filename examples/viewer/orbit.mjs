// A volume seen from outside: along each line of sight, the entry furthest
// from zero. Drag it, or use the arrow keys, to turn it; it never turns by
// itself.

const EDGES = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]];
const START = { yaw: 0.6, pitch: 0.4 };

// The view's axes, as rows: right, up, and towards the eye. The first index
// is drawn upright when the volume has not been turned.
export function axes(yaw, pitch) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  return [[0, -sy, cy], [cp, -sp * cy, -sp * sy], [sp, cp * cy, cp * sy]];
}

// size x size numbers, NaN where a line of sight misses the volume: what is
// furthest from zero among the entries it meets, a step of `stride` apart.
export function project(data, shape, yaw, pitch, size, stride = 1) {
  const [r, u, w] = axes(yaw, pitch), [n0, n1, n2] = shape;
  const reach = Math.hypot(n0, n1, n2) / 2, out = new Float64Array(size * size).fill(NaN);
  const half = [n0 / 2, n1 / 2, n2 / 2];
  for (let j = 0; j < size; j += 1) {
    const b = reach * (1 - 2 * (j + 0.5) / size);
    for (let i = 0; i < size; i += 1) {
      const a = reach * (2 * (i + 0.5) / size - 1);
      // where the line enters and leaves the box
      let t0 = -reach, t1 = reach;
      for (let k = 0; k < 3; k += 1) {
        const at = a * r[k] + b * u[k];
        if (Math.abs(w[k]) < 1e-9) { if (Math.abs(at) >= half[k]) t1 = -Infinity; continue; }
        const p = (-half[k] - at) / w[k], q = (half[k] - at) / w[k];
        t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q));
      }
      let best = NaN, big = -1;
      for (let t = t0 + stride / 2; t < t1; t += stride) {
        const x = Math.floor(a * r[0] + b * u[0] + t * w[0] + half[0]);
        const y = Math.floor(a * r[1] + b * u[1] + t * w[1] + half[1]);
        const z = Math.floor(a * r[2] + b * u[2] + t * w[2] + half[2]);
        if (x < 0 || y < 0 || z < 0 || x >= n0 || y >= n1 || z >= n2) continue;
        const v = data[(x * n1 + y) * n2 + z];
        if (Math.abs(v) > big) { big = Math.abs(v); best = v; }
      }
      out[j * size + i] = best;
    }
  }
  return out;
}

// how: {lo, hi, lut, ink, surface}, the scale and colours of plots.mjs.
export function orbit(f, data, shape, how) {
  const side = Math.min(360, Math.max(240, (f.clientWidth || 360))), dpr = window.devicePixelRatio || 1;
  const c = document.createElement("canvas");
  c.width = c.height = Math.round(side * dpr);
  c.style.width = c.style.height = `${side}px`;
  c.className = "orbit";
  c.tabIndex = 0;
  c.setAttribute("role", "img");
  f.append(c);
  const read = document.createElement("div");
  read.className = "note";
  f.append(read);
  const g = c.getContext("2d"), small = document.createElement("canvas");
  const view = { ...START };
  let waiting = 0;

  function draw(fast) {
    const n = Math.round(fast ? side / 3 : side), z = project(data, shape, view.yaw, view.pitch, n, fast ? 1.5 : 0.75);
    small.width = small.height = n;
    const s = small.getContext("2d"), img = s.createImageData(n, n), span = how.hi - how.lo || 1;
    for (let k = 0; k < n * n; k += 1) {
      if (Number.isNaN(z[k])) continue;
      const q = Math.max(0, Math.min(255, Math.round(255 * (z[k] - how.lo) / span)));
      for (let b = 0; b < 3; b += 1) img.data[4 * k + b] = how.lut[3 * q + b];
      img.data[4 * k + 3] = 255;
    }
    s.putImageData(img, 0, 0);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = how.surface;
    g.fillRect(0, 0, side, side);
    g.imageSmoothingEnabled = true;
    g.drawImage(small, 0, 0, side, side);
    // the box, its nearer edges stronger, and the three axes by name
    const [r, u, w] = axes(view.yaw, view.pitch), reach = Math.hypot(...shape) / 2;
    const corner = (k) => [k & 4 ? 0.5 : -0.5, k & 2 ? 0.5 : -0.5, k & 1 ? 0.5 : -0.5].map((v, a) => v * shape[a]);
    const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
    const at = (p) => [side / 2 + dot(p, r) / reach * side / 2, side / 2 - dot(p, u) / reach * side / 2];
    g.lineWidth = 1;
    for (const [p, q] of EDGES) {
      const A = corner(p), B = corner(q), near = dot(A, w) + dot(B, w) > 0;
      g.strokeStyle = how.ink;
      g.globalAlpha = near ? 0.75 : 0.2;
      g.beginPath(); g.moveTo(...at(A)); g.lineTo(...at(B)); g.stroke();
    }
    g.globalAlpha = 1;
    g.font = "12px system-ui, sans-serif";
    g.textAlign = "center"; g.textBaseline = "middle";
    [[4, "first"], [2, "second"], [1, "third"]].forEach(([k, name]) => {
      const [x0, y0] = at(corner(0)), [x1, y1] = at(corner(k));
      if (Math.hypot(x1 - x0, y1 - y0) < 24) return;     // seen end on
      const x = (x0 + x1) / 2, y = (y0 + y1) / 2, wide = g.measureText(name).width + 8;
      g.fillStyle = how.surface;
      g.fillRect(x - wide / 2, y - 8, wide, 16);
      g.fillStyle = how.ink;
      g.fillText(name, x, y);
    });
    // where all three indices are 0
    g.beginPath(); g.arc(...at(corner(0)), 3.5, 0, 2 * Math.PI); g.fill();
    const deg = (v) => Math.round(v * 180 / Math.PI);
    read.textContent = `Turned ${deg(view.yaw)}°, tilted ${deg(view.pitch)}°. Drag it or use the arrow keys; Home puts it back. The dot is where every index is 0.`;
    c.setAttribute("aria-label", `The volume from outside, turned ${deg(view.yaw)} degrees, tilted ${deg(view.pitch)} degrees. Arrow keys turn it, Home puts it back.`);
  }
  // rough while it moves, then once in full
  const moved = () => {
    view.pitch = Math.max(-Math.PI / 2, Math.min(Math.PI / 2, view.pitch));
    view.yaw = Math.atan2(Math.sin(view.yaw), Math.cos(view.yaw));
    draw(true);
    clearTimeout(waiting);
    waiting = setTimeout(() => draw(false), 140);
  };

  let held = null;
  c.addEventListener("pointerdown", (e) => { held = { x: e.clientX, y: e.clientY }; c.setPointerCapture(e.pointerId); });
  c.addEventListener("pointermove", (e) => {
    if (!held) return;
    view.yaw -= (e.clientX - held.x) * 0.01;
    view.pitch += (e.clientY - held.y) * 0.01;
    held = { x: e.clientX, y: e.clientY };
    moved();
  });
  for (const end of ["pointerup", "pointercancel"]) c.addEventListener(end, () => { held = null; });
  c.addEventListener("keydown", (e) => {
    const step = e.shiftKey ? 0.35 : 0.1;
    const turn = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
    if (e.key === "Home") Object.assign(view, START);
    else if (turn) { view.yaw += turn[0]; view.pitch += turn[1]; } else return;
    e.preventDefault();
    moved();
  });
  draw(false);
  return f;
}
