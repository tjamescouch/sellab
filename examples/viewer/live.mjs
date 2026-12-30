// A sellab session on this machine, seen here as it runs: `:serve` prints the
// address, this page is what it serves, and each tensor the session makes
// arrives over one WebSocket (src/sellab/_serve.py says how).
import { decode } from "./data.mjs";

export function live(token, { keep, open, say, empty }) {
  const socket = new WebSocket(`ws://${location.host}/live?token=${encodeURIComponent(token)}`);
  socket.binaryType = "arraybuffer";
  let head = null, joined = false, last = "", waiting = 0;
  const arrived = (e, data) => {
    const reduced = e.of ? `, every few entries of ${e.of.join(" × ")}` : "";
    keep({ key: e.key, name: e.key, origin: `[${e.origin}${reduced}]`, shape: "value" in e ? [] : e.shape, data });
    // the newest is what there is to look at; a burst opens only its last
    last = e.key;
    clearTimeout(waiting);
    waiting = setTimeout(() => open(last), 60);
  };
  socket.onopen = () => { joined = true; say("Watching the sellab session on this machine. What it makes appears in the list as it is made."); };
  socket.onmessage = (m) => {
    if (typeof m.data !== "string") { if (head) arrived(head, Float64Array.from(decode(head, m.data))); head = null; return; }
    const e = JSON.parse(m.data);
    if (e.emptied) { clearTimeout(waiting); empty(); say("The session was emptied."); return; }
    if ("value" in e) arrived(e, Float64Array.of(Number(e.value)));
    else if (e.bytes) head = e;
  };
  socket.onclose = () => say(joined ? "The sellab session has ended, or stopped serving. What it sent is still here."
    : "No sellab session answers at this address. In sellab, :serve prints the one to open.", joined ? undefined : "message");
}
