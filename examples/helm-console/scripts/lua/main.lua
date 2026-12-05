-- Helm station, Lua entry point (section 7.4). The same functions as main.js.
-- The layout calls them with {fn:name}. They read data and return a value.

function alertFill(data)
  if data.alert == "red" then return "#ef6b6b" end
  return "#5fd3e0"
end

function frameFill(data)
  if data.alert == "red" then return "#6b3434" end
  return "#2a3e6a"
end

function hullColour(data)
  if data.hull.cur < data.hull.max / 4 then return "alert" end
  return "ok"
end

function selectedCid(data)
  return data.ui.cid
end

function speedReadout(data)
  return string.format("speed %.1f m/s   bearing %.0f",
    data.nav.speed_mps, data.nav.bearing.az)
end
