local atlas = dofile(os.getenv("HOME") .. "/.config/hypr/atlas.lua")
hl.monitor({output="", mode="preferred", position="auto", scale=1})
hl.env("XCURSOR_SIZE","24")
hl.env("HYPRCURSOR_SIZE","24")
hl.env("MOZ_ENABLE_WAYLAND","1")
hl.on("hyprland.start", function()
    hl.exec_cmd([[swaybg -m fill -i "$HOME/.config/hypr/wallpaper_effects/.wallpaper_current"]])
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE")
    for _,cmd in ipairs({"swayosd-server","wl-paste --type text --watch cliphist store","wl-paste --type image --watch cliphist store","waybar","mako","hypridle","/usr/lib/polkit-kde-authentication-agent-1"}) do
        hl.exec_cmd(cmd)
    end
end)

hl.config({
    general = {
        gaps_in=4, gaps_out=8, border_size=2, resize_on_border=true, layout="dwindle",
        col={
            active_border={colors={"rgba("..atlas[1].."ee)","rgba("..atlas[2].."ee)"},angle=45},
            inactive_border="rgba("..atlas[3].."aa)"
        }
    },
    decoration={rounding=8, blur={enabled=true,size=5,passes=3}, shadow={enabled=false}},
    dwindle={preserve_split=true},
    misc={disable_hyprland_logo=true, disable_splash_rendering=true, background_color="rgb(000000)"},
    input={kb_layout="br", kb_model="abnt2", touchpad={tap_to_click=true, natural_scroll=false}}
})
hl.gesture({fingers=3, direction="horizontal", action="workspace"})
hl.curve("fast",{type="bezier",points={{0.2,0.9},{0.2,1}}})
for _,leaf in ipairs({"windows","fade","workspaces","border"}) do
    hl.animation({leaf=leaf,enabled=true,speed=2.5,bezier="fast"})
end

local mainMod="SUPER"
local function launch(key,cmd)
    hl.bind("SUPER + "..key,hl.dsp.exec_cmd(cmd))
end
launch("Return","kitty")
launch("D","wofi --show drun")
launch("R","wofi --show drun")
launch("E","thunar")
launch("B","chromium")
launch("L","hyprlock")
launch("A","pavucontrol")
launch("W",[[python3 "$HOME/.config/hypr/UserScripts/atlas-wall.py"]])
hl.bind("Print",hl.dsp.exec_cmd([[area=$(slurp) && grim -g "$area" - | wl-copy --type image/png]]))
hl.bind("SUPER + Q",hl.dsp.window.close())
hl.bind("SUPER + C",hl.dsp.window.close())
hl.bind("SUPER + SHIFT + E",hl.dsp.exit())
hl.bind("SUPER + F",hl.dsp.window.fullscreen())
hl.bind("SUPER + V",hl.dsp.window.float({action="toggle"}))
for key,dir in pairs({left="left",right="right",up="up",down="down",H="left",K="up",J="down"}) do
    hl.bind("SUPER + "..key,hl.dsp.focus({direction=dir}))
end

for i = 1, 10 do
    local key = i % 10 -- 10 maps to key 0
    hl.bind(mainMod .. " + " .. key,             hl.dsp.focus({ workspace = i}))
    hl.bind(mainMod .. " + SHIFT + " .. key,     hl.dsp.window.move({ workspace = i }))
end

-- Example special workspace (scratchpad)
hl.bind(mainMod .. " + S",         hl.dsp.workspace.toggle_special("magic"))
hl.bind(mainMod .. " + SHIFT + S", hl.dsp.window.move({ workspace = "special:magic" }))

-- Scroll through existing workspaces with mainMod + scroll
hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))

-- Move/resize windows with mainMod + LMB/RMB and dragging
hl.bind(mainMod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mainMod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- Teclas multimídia e alternativas sem depender do modo Fn.
local function media(symbol, key, command, repeatable)
    hl.bind(symbol, hl.dsp.exec_cmd(command), {locked=true, repeating=repeatable or false})
    if key then
        hl.bind("SUPER + "..key, hl.dsp.exec_cmd(command), {repeating=repeatable or false})
    end
end
media("XF86AudioMute", "F1", "swayosd-client --output-volume mute-toggle")
media("XF86AudioLowerVolume", "F2", "swayosd-client --output-volume lower", true)
media("XF86AudioRaiseVolume", "F3", "swayosd-client --max-volume 100 --output-volume raise", true)
media("XF86AudioPrev", "F4", "playerctl previous")
media("XF86AudioPlay", "F5", "playerctl play-pause")
media("XF86AudioPause", nil, "playerctl play-pause")
media("XF86AudioNext", "F6", "playerctl next")
media("XF86AudioMicMute", "F7", "swayosd-client --input-volume mute-toggle")
media("XF86MonBrightnessDown", "F11", "swayosd-client --min-brightness 1 --brightness lower", true)
media("XF86MonBrightnessUp", "F12", "swayosd-client --brightness raise", true)

local pad = "dll0641:00-06cb:7621-touchpad"
local enabled = true
local function setPad(value)
    enabled = value
    hl.device({name=pad, enabled=value, scroll_method="2fg", tap_to_click=true,
        tap_and_drag=true, disable_while_typing=true, tap_button_map="lrm"})
end
setPad(true)
local function togglePad()
    setPad(not enabled)
    hl.exec_cmd(enabled and "notify-send -t 1400 Touchpad Ativado" or "notify-send -t 1400 Touchpad Desativado")
end
hl.bind("SUPER + F9", togglePad)
hl.bind("XF86TouchpadToggle", togglePad)

-- Example window rules that are useful

local suppressMaximizeRule = hl.window_rule({
    -- Ignore maximize requests from all apps. You'll probably like this.
    name  = "suppress-maximize-events",
    match = { class = ".*" },

    suppress_event = "maximize",
})
-- suppressMaximizeRule:set_enabled(false)

hl.window_rule({
    -- Fix some dragging issues with XWayland
    name  = "fix-xwayland-drags",
    match = {
        class      = "^$",
        title      = "^$",
        xwayland   = true,
        float      = true,
        fullscreen = false,
        pin        = false,
    },

    no_focus = true,
})

-- Layer rules also return a handle.
-- local overlayLayerRule = hl.layer_rule({
--     name  = "no-anim-overlay",
--     match = { namespace = "^my-overlay$" },
--     no_anim = true,
-- })
-- overlayLayerRule:set_enabled(false)

-- Hyprland-run windowrule
hl.window_rule({
    name  = "move-hyprland-run",
    match = { class = "hyprland-run" },

    move  = "20 monitor_h-120",
    float = true,
})

-- Atlas
launch("SHIFT + V","~/.config/hypr/atlas-menu clipboard")
launch("SHIFT + B","blueman-manager")
launch("Escape","~/.config/hypr/atlas-menu power")
launch("N","makoctl restore")
hl.bind("SHIFT + Print",hl.dsp.exec_cmd("~/.config/hypr/atlas-menu capture"))
hl.window_rule({
    name="atlas-settings",
    match={class="(?i)^(org[.]pulseaudio[.]pavucontrol|pavucontrol|blueman-manager|blueman|org[.]blueman[.]Manager)$"},
    float=true, center=true
})
hl.layer_rule({name="atlas-wofi",match={namespace="wofi"},blur=true})
hl.layer_rule({name="atlas-waybar",match={namespace="waybar"},blur=false})
