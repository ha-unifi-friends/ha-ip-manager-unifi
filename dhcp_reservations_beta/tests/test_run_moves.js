// Unit tests for runMoves (CleanUp): swaps resolve, a blocked target is reported instead of looping (node dhcp_reservations_beta/tests/test_run_moves.js)
const fs = require("fs");
const html = fs.readFileSync(require("path").join(__dirname, "..", "app", "static", "index.html"), "utf8");
const i = html.indexOf("async function runMoves"), j = html.indexOf("// after a pool change UniFi", i);
const src = html.slice(i, j);
const ipNum = ip => ip.split(".").reduce((a, b) => a * 256 + +b, 0), ipStr = x => [x >>> 24, (x >> 16) & 255, (x >> 8) & 255, x & 255].join(".");
function make(failMac) {
  const calls = [];
  const env = {
    state: { clients: [{ mac: "x", name: "Stays" }, { mac: "a", name: "A" }, { mac: "b", name: "B" }, { mac: "c", name: "C" }] },
    I18N: { tr: s => s }, ipStr, net: () => ({}), planNet: () => ({ r: { start: ipNum("192.168.30.0"), end: ipNum("192.168.30.255") }, gw: ipNum("192.168.30.1") }),
    clientBody: (c, x) => ({ mac: c.mac, ...x }),
    api: async (p, body) => { calls.push(`${body.mac}->${body.fixed_ip}`); if (calls.length > 50) throw new Error("LOOP"); if (body.mac === failMac) throw new Error("refused"); return {}; },
  };
  const f = new Function(...Object.keys(env), `${src}; return runMoves;`)(...Object.values(env));
  return { f, calls };
}
const it = (mac, from, ip) => ({ c: { mac }, from, ip, netId: "n", b: { busy: new Map() } });
const assert = require("assert");
(async () => {
  const run = async (failMac, items, held) => { const t = make(failMac), res = []; await t.f(items, new Map(held), (x, ok, m) => res.push(`${x.c.mac}:${ok}${m ? ":" + m : ""}`)); return { res: res.join(", "), calls: t.calls }; };
  let r = await run(null, [it("a", "192.168.30.10", "192.168.30.11"), it("b", "192.168.30.11", "192.168.30.10")], [["192.168.30.10", "a"], ["192.168.30.11", "b"]]);
  assert.strictEqual(r.res, "b:true, a:true"); assert.strictEqual(r.calls.length, 3);
  r = await run(null, [it("a", "192.168.30.10", "192.168.30.20"), it("b", "192.168.30.11", "192.168.30.12")], [["192.168.30.10", "a"], ["192.168.30.11", "b"], ["192.168.30.20", "x"]]);
  assert.strictEqual(r.res, "b:true, a:false:192.168.30.20 is still reserved for Stays"); assert.strictEqual(r.calls.length, 1);
  r = await run("b", [it("a", "192.168.30.10", "192.168.30.11"), it("b", "192.168.30.11", "192.168.30.12")], [["192.168.30.10", "a"], ["192.168.30.11", "b"]]);
  assert.strictEqual(r.res, "b:false:refused, a:false:192.168.30.11 is still reserved for B");
  r = await run(null, [it("a", "192.168.30.10", "192.168.30.11"), it("b", "192.168.30.11", "192.168.30.12"), it("c", "192.168.30.12", "192.168.30.10")], [["192.168.30.10", "a"], ["192.168.30.11", "b"], ["192.168.30.12", "c"]]);
  assert.strictEqual(r.res, "c:true, b:true, a:true");
  console.log("runMoves: 4 cases ok");
})().catch(e => { console.error(e.message); process.exit(1); });
