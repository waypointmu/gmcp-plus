-- Bridge, Lua entry point (section 7.4). The same functions as main.js, with the same names,
-- and the cairn-lua library, which mirrors cairn-js.
local cairn = require("cairn")

local state = { hit_until = 0, new_contacts = {} }

function start(api)
  api:on("data", "Space.Contacts", function(doc, patch)
    for id, _ in pairs(patch.contacts or {}) do
      if not (doc.contacts or {})[id] then state.new_contacts[id] = true end
    end
  end)
  api:on("event", "hit", function()
    state.hit_until = os.time() * 1000 + 400
  end)
end

function shipText(d) return string.upper(d.ship.name) .. "   " .. d.ship.class end
function stardateText(d) return string.format("SD %.1f   %s", d.ship.stardate, string.upper(d.ship.mode)) end
function statusText(d)
  return string.format("HULL %d%%   CORE %d%%   LOCK %s   %s",
    d.damage.hull.cur, d.power.core_pct, d.contacts.lock or "none", string.upper(d.ship.alert))
end
function alertText(d) return "ALERT " .. string.upper(d.ship.alert) end
function onAlert(d) return d.ship.alert == "red" or d.ship.alert == "yellow" end
function hitNow() return os.time() * 1000 < state.hit_until end
function hullPct(d) return math.floor(100 * d.damage.hull.cur / d.damage.hull.max + 0.5) end
function contactRows(d)
  local rows = {}
  for _, c in pairs(d.contacts.contacts or {}) do table.insert(rows, c) end
  return rows
end
