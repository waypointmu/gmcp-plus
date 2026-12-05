// Bridge, JavaScript entry point (section 7.4). The layout calls these functions with {fn:name}.
// The client's cairn-js library provides the data and element calls; these names are the ones
// in the library's API. Nothing here sends a command: the layout's buttons do that.
import { data, computed } from "cairn";

const state = { hitUntil: 0, newContacts: new Set() };

export function start(api) {
  // A patch to the contacts subscription adds contacts: highlight the new ones.
  api.on("data", "Space.Contacts", (doc, patch) => {
    for (const id of Object.keys(patch?.contacts ?? {})) {
      if (!(doc.contacts ?? {})[id]) state.newContacts.add(id);
    }
  });
  // A hit (GNext.Event type hit) flickers the content area for 400 ms.
  api.on("event", "hit", () => { state.hitUntil = Date.now() + 400; });
}

export function shipText(d) { return d.ship.name.toUpperCase() + "   " + d.ship.class; }
export function stardateText(d) { return "SD " + d.ship.stardate.toFixed(1) + "   " + d.ship.mode.toUpperCase(); }
export function statusText(d) {
  return "HULL " + d.damage.hull.cur + "%   CORE " + d.power.core_pct + "%   LOCK " +
         (d.contacts.lock ?? "none") + "   " + d.ship.alert.toUpperCase();
}
export function alertText(d) { return "ALERT " + d.ship.alert.toUpperCase(); }
export function onAlert(d) { return d.ship.alert === "red" || d.ship.alert === "yellow"; }
export function hitNow() { return Date.now() < state.hitUntil; }
export function hullPct(d) { return Math.round(100 * d.damage.hull.cur / d.damage.hull.max); }
export function contactRows(d) { return Object.values(d.contacts.contacts ?? {}); }
