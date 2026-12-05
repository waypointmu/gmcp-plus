// Bridge entry, JavaScript (SPEC section 7.12). Core language and core API only: no cairn.
// The layout names these functions; each receives `data`, the snapshot keyed by package.
const state = { hit: false, newContacts: new Set() };

export function start(gnext) {
  gnext.on("data", "Space.Contacts", (doc, patch) => {
    for (const id of Object.keys(patch?.contacts ?? {})) {
      if (!(doc.contacts ?? {})[id]) state.newContacts.add(id);
    }
  });
  // A hit lights the content area for 400 ms.
  gnext.on("event", "hit", () => {
    state.hit = true;
    gnext.timer(400, () => { state.hit = false; });
  });
}

const ship = (d) => d["Space.Ship.Status"];

export function shipName(d) { return ship(d).name.toUpperCase(); }
export function shipRegistry(d) { return ship(d).registry; }
export function shipLocation(d) { return ship(d).location; }
export function stardate(d) { return "SD " + ship(d).stardate.toFixed(1); }
export function mode(d) { return ship(d).mode.toUpperCase(); }
export function alertText(d) { return "ALERT " + ship(d).alert.toUpperCase(); }
export function onAlert(d) { return ship(d).alert === "red" || ship(d).alert === "yellow"; }
export function hitNow() { return state.hit; }
export function hullPct(d) {
  const h = d["Space.Damage.Stat"].hull;
  return Math.round((100 * h.cur) / h.max);
}
export function hullCoreText(d) {
  return "CORE " + d["Space.Power"].core_pct + "%   HULL " + hullPct(d) + "%";
}
export function statusText(d) {
  return "HULL " + hullPct(d) + "%   CORE " + d["Space.Power"].core_pct + "%";
}
export function coreText(d) { return "CORE " + d["Space.Power"].core_pct + "%"; }
export function hullText(d) { return "HULL " + hullPct(d) + "%"; }
export function targetLockText(d) {
  return "TARGET LOCK: " + (d["Space.Contacts"].lock ?? "none");
}
export function consoleName(d) { return ship(d).mode.toUpperCase() + " CONSOLE"; }
export function clientName() { return "SQUATCLIENT"; }
export function shieldsWeaponsText(d) {
  return "SHIELDS " + d["Space.Power"].shields + "%   WEAPONS " + d["Space.Power"].weapons + "%";
}
const POWER = ["warp", "impulse", "shields", "weapons", "sensors", "life_support"];
const row = (d, n) => {
  const r = Object.values(d["Space.Contacts"].contacts ?? {})[n - 1];
  return r ? r.id + "  " + r.name + "  " + r.bearing + "  " + r.range : "";
};
export function contactRow1(d) { return row(d, 1); }
export function contactRow2(d) { return row(d, 2); }
export function contactRow3(d) { return row(d, 3); }
export function contactRow4(d) { return row(d, 4); }
export function contactRow5(d) { return row(d, 5); }
export function contactRow6(d) { return row(d, 6); }
export function powerValue1(d) { return String(d["Space.Power"][POWER[0]]).padStart(3); }
export function powerValue2(d) { return String(d["Space.Power"][POWER[1]]).padStart(3); }
export function powerValue3(d) { return String(d["Space.Power"][POWER[2]]).padStart(3); }
export function powerValue4(d) { return String(d["Space.Power"][POWER[3]]).padStart(3); }
export function powerValue5(d) { return String(d["Space.Power"][POWER[4]]).padStart(3); }
export function powerValue6(d) { return String(d["Space.Power"][POWER[5]]).padStart(3); }
