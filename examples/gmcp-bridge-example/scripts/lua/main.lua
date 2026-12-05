-- Bridge entry, Lua (SPEC section 7.12). Core language and core API only: no cairn.
-- Each function receives `data`, the snapshot keyed by package name.
local state = { hit = false, new_contacts = {} }

function start(gnext)
  gnext:on("data", "Space.Contacts", function(doc, patch)
    for id, _ in pairs((patch and patch.contacts) or {}) do
      if not ((doc.contacts or {})[id]) then state.new_contacts[id] = true end
    end
  end)
  -- A hit lights the content area for 400 ms.
  gnext:on("event", "hit", function()
    state.hit = true
    gnext:timer(400, function() state.hit = false end)
  end)
end

local function ship(d) return d["Space.Ship.Status"] end

function shipName(d) return string.upper(ship(d).name) end
function shipRegistry(d) return ship(d).registry end
function shipLocation(d) return ship(d).location end
function stardate(d) return string.format("SD %.1f", ship(d).stardate) end
function mode(d) return string.upper(ship(d).mode) end
function alertText(d) return "ALERT " .. string.upper(ship(d).alert) end
function onAlert(d)
  return ship(d).alert == "red" or ship(d).alert == "yellow"
end
function hitNow() return state.hit end
function hullPct(d)
  local h = d["Space.Damage.Stat"].hull
  return math.floor(100 * h.cur / h.max + 0.5)
end
function hullCoreText(d)
  return string.format("CORE %d%%   HULL %d%%", d["Space.Power"].core_pct, hullPct(d))
end
function statusText(d)
  return string.format("HULL %d%%   CORE %d%%", hullPct(d), d["Space.Power"].core_pct)
end
function coreText(d) return string.format("CORE %d%%", d["Space.Power"].core_pct) end
function hullText(d) return string.format("HULL %d%%", hullPct(d)) end
function targetLockText(d)
  return "TARGET LOCK: " .. (d["Space.Contacts"].lock or "none")
end
function consoleName(d) return string.upper(ship(d).mode) .. " CONSOLE" end
function clientName() return "SQUATCLIENT" end
function shieldsWeaponsText(d)
  return string.format("SHIELDS %d%%   WEAPONS %d%%", d["Space.Power"].shields, d["Space.Power"].weapons)
end
local POWER = { "warp", "impulse", "shields", "weapons", "sensors", "life_support" }
local function row(d, n)
  local rows = {}
  for _, c in pairs(d["Space.Contacts"].contacts or {}) do table.insert(rows, c) end
  local r = rows[n]
  if not r then return "" end
  return r.id .. "  " .. r.name .. "  " .. r.bearing .. "  " .. r.range
end
function contactRow1(d) return row(d, 1) end
function contactRow2(d) return row(d, 2) end
function contactRow3(d) return row(d, 3) end
function contactRow4(d) return row(d, 4) end
function contactRow5(d) return row(d, 5) end
function contactRow6(d) return row(d, 6) end
local function power(d, n) return string.format("%3d", d["Space.Power"][POWER[n]]) end
function powerValue1(d) return power(d, 1) end
function powerValue2(d) return power(d, 2) end
function powerValue3(d) return power(d, 3) end
function powerValue4(d) return power(d, 4) end
function powerValue5(d) return power(d, 5) end
function powerValue6(d) return power(d, 6) end
