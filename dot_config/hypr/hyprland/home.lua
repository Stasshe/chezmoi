-- Home desk layout. Applied only while the home Philips monitor is connected,
-- and loaded after the Display Settings layout so it takes precedence there.
local homeMonitor = "Philips Consumer Electronics Company 27E1N2600A UHB2636054168"

local function isHomeConnected()
    for _, monitor in ipairs(hl.get_monitors()) do
        if monitor.description == homeMonitor then
            return true
        end
    end
    return false
end

local homeConnected = isHomeConnected()

if homeConnected then
    hl.monitor({
        output = "desc:" .. homeMonitor,
        mode = "2560x1440@60",
        position = "0x0",
        scale = 1,
        vrr = 0
    })
    hl.monitor({
        output = "eDP-1",
        mode = "1916x1200@60",
        position = "325x1440",
        scale = 1,
        bitdepth = 10,
        vrr = 0
    })
end

-- Monitor rules are evaluated at config load, so re-read the config when the
-- home monitor appears or disappears.
local function reloadOnHomeChange()
    if isHomeConnected() ~= homeConnected then
        hl.dispatch(hl.dsp.reload_config())
    end
end

hl.on("monitor.added", reloadOnHomeChange)
hl.on("monitor.removed", reloadOnHomeChange)
