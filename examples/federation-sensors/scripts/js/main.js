// Sensors console, JavaScript entry point (section 7.4).
// The layout calls these functions with {fn:name}. The script also listens for data: when
// the Space.Contacts subscription delivers a patch that adds a contact, the new contact is
// recorded here and highlighted by the table.

const state = { newIds: new Set(), lastCount: 0, lastReport: "none" };

export function start(api) {
  // A new contact arrives as a patch to Space.Contacts. Listen for the patch, not the
  // whole document, so the highlight is only for contacts that were just added.
  api.on("data", "Space.Contacts", (doc, patch) => {
    const added = Object.keys(patch?.contacts ?? {}).filter(id => !(id in (doc.contacts ?? {})) || patch.contacts[id] !== null);
    for (const id of added) state.newIds.add(id);
    api.log.info("contacts: " + added.length + " new");
  });
  api.on("event", "Space.Scan.Report", ev => {
    state.lastReport = ev.kind + " on contact " + ev.cid;
  });
}

export function alertFill(data) {
  return data.ship.alert === "red" ? "#ff3030" : "#66dd88";
}

export function onAlert(data) {
  return data.ship.alert === "red" || data.ship.alert === "yellow";
}

export function selectedCid(data) {
  return data.ui.cid ?? null;
}

export function hasSelection(data) {
  return data.ui.cid != null;
}

export function newContactIds(data) {
  return [...state.newIds];
}

export function lastReport(data) {
  return "Last report: " + state.lastReport;
}

export function scanFields(data) {
  const report = data.scan[data.ui.scan_mode ?? "passive"]?.[data.ui.cid];
  return report ? report.fields : [];
}
