// Entry point, JavaScript. Runs only if the client runs JavaScript and resolves cairn.
export function hullColour(data) {
  return data.hp < data.maxhp / 4 ? "alert" : "ok";
}
export function start(api) {
  api.log.info("example console started");
}
