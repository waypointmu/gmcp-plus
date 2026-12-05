-- Entry point, Lua. Runs only if the client runs Lua and the entry's requirements are met.
function hullColour(data)
  if data.hp < data.maxhp / 4 then return "alert" end
  return "ok"
end
