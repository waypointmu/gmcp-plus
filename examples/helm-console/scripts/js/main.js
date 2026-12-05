// Helm station, JavaScript entry point (section 7.4).
// The layout calls these functions with {fn:name}. Each one reads the current data and
// returns a value. A function never sends a command: the layout's buttons do that.

export function alertFill(data) {
  return data.alert === "red" ? "#ef6b6b" : "#5fd3e0";
}

export function frameFill(data) {
  return data.alert === "red" ? "#6b3434" : "#2a3e6a";
}

export function hullColour(data) {
  return data.hull.cur < data.hull.max / 4 ? "alert" : "ok";
}

export function selectedCid(data) {
  return data.ui.cid ?? null;
}

export function speedReadout(data) {
  const nav = data.nav;
  return "speed " + nav.speed_mps.toFixed(1) + " m/s   bearing " + nav.bearing.az.toFixed(0);
}

export function start(api) {
  api.log.info("helm station started");
}
