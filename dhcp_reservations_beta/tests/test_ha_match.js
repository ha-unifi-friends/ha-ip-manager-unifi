// Unit tests for haMatchAll in the UI (node dhcp_reservations_beta/tests/test_ha_match.js) – same cases as test_ha_match.py
const fs = require("fs");
const path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "app", "static", "index.html"), "utf8");
const src = html.slice(html.indexOf("// ha-match:start"), html.indexOf("// ha-match:end"));
if (!src) throw new Error("haMatchAll not found");
const haMatchAll = new Function(`${src}; return haMatchAll;`)();
const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "ha_match_cases.json"), "utf8"));
let fail = 0;
for (const c of cases) {
  const got = haMatchAll(c.clients, c.devs);
  for (const [mac, want] of Object.entries(c.expect)) {
    const m = got[mac], have = m ? [m.via, m.devs.map(d => d.id)] : null;
    if (JSON.stringify(have) !== JSON.stringify(want)) { fail++; console.log(`FAIL ${c.name}: ${mac} got ${JSON.stringify(have)} want ${JSON.stringify(want)}`); }
  }
  const ids = Object.values(got).flatMap(m => m.devs.map(d => d.id));
  if (new Set(ids).size !== ids.length) { fail++; console.log(`FAIL ${c.name}: a HA device belongs to two clients`); }
}
console.log(`${cases.length} cases, ${fail} failures`);
process.exit(fail ? 1 : 0);
