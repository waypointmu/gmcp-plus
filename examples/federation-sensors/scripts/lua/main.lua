-- Sensors console, Lua entry point (section 7.4). The same functions as main.js.
-- The script listens for patches to Space.Contacts and records the contacts that are new.

local state = { new_ids = {}, last_report = "none" }

function start(api)
  api.on("data", "Space.Contacts", function(doc, patch)
    for id, v in pairs(patch.contacts or {}) do
      if v ~= nil and (doc.contacts == nil or doc.contacts[id] == nil) then
        state.new_ids[id] = true
      end
    end
  end)
  api.on("event", "Space.Scan.Report", function(ev)
    state.last_report = ev.kind .. " on contact " .. ev.cid
  end)
end

function alertFill(data)
  if data.ship.alert == "red" then return "#ff3030" end
  return "#66dd88"
end

function onAlert(data)
  return data.ship.alert == "red" or data.ship.alert == "yellow"
end

function selectedCid(data) return data.ui.cid end
function hasSelection(data) return data.ui.cid ~= nil end

function newContactIds(data)
  local ids = {}
  for id in pairs(state.new_ids) do table.insert(ids, id) end
  return ids
end

function lastReport(data)
  return "Last report: " .. state.last_report
end
