# ⚡ Arch Linux · Hyprland 0.57 (Lua) Dotfiles

![Hyprland Desktop Preview](assets/preview.jpg)

Clean, lightweight, dynamic-accent **Hyprland 0.57 Lua** desktop configuration for Arch Linux — designed for low power draw, fast responsiveness, and cohesive neon/dark styling across every component.

---

## ✨ Highlights

- **Native Hyprland 0.57 Lua config** (`config/hypr/hyprland.lua`) with modular color palette (`atlas.lua`, `atlas-lock.conf`).
- **Dynamic Wallpaper Theme Sync** (`UserScripts/atlas-wall.py`) — pick a wallpaper and automatically regenerate matching accents for Hyprland borders, Waybar, Mako, and Hyprlock.
- **Custom Waybar** with live notification center (`notifications.py`) and Arch package update counter (`updates.py`).
- **Quick Utility Menus** (`atlas-menu`) — clipboard history (`cliphist` + `wofi`), power menu with confirmation, and region capture (`grim` + `slurp` + `swappy`).
- **Hardware-Friendly Defaults** — ABNT2 (`br`) keyboard layout, 3-finger touchpad workspace gestures, `swayosd` volume/brightness HUD, `hyprlock` + `hypridle` screen locking, and lightweight blur/no shadows.

---

## 📦 Dependencies (Arch Linux)

```bash
sudo pacman -S --needed \
  hyprland xdg-desktop-portal-hyprland xdg-desktop-portal-gtk \
  waybar wofi mako kitty hyprlock hypridle swaybg swayosd \
  grim slurp swappy wl-clipboard cliphist playerctl brightnessctl \
  thunar pavucontrol blueman polkit-kde-agent ttf-jetbrains-mono-nerd \
  greetd greetd-tuigreet
```

---

## 🚀 Installation

```bash
git clone https://github.com/abraaoxlucas45-hue/hyprland-dotfiles.git
cd hyprland-dotfiles
chmod +x install.sh
./install.sh
```

> Existing folders under `~/.config/{hypr,waybar,mako,wofi,kitty}` are automatically backed up to `~/.config/dotfiles-backup-<timestamp>/` before installation.

*(Note: Touchpad toggle in `hyprland.lua` targets device `dll0641:00-06cb:7621-touchpad` — update the `pad` variable using `hyprctl devices` for your laptop model.)*

---

## ⌨️ Keybindings

| Shortcut | Action |
|---|---|
| `Super + Enter` | Open terminal (`kitty`) |
| `Super + D` / `Super + R` | App launcher (`wofi`) |
| `Super + E` | File manager (`thunar`) |
| `Super + B` | Browser (`chromium`) |
| `Super + W` | Dynamic wallpaper selector (`atlas-wall.py`) |
| `Super + Q` / `Super + C` | Close active window |
| `Super + F` / `Super + V` | Fullscreen / Toggle floating |
| `Super + 1..0` | Switch workspace `1..10` (`+ Shift` to move window) |
| `Super + S` | Toggle scratchpad (`special:magic`) |
| `Super + L` | Lock screen (`hyprlock`) |
| `Super + Esc` | Power menu (`atlas-menu power`) |
| `Super + Shift + V` | Clipboard history (`cliphist`) |
| `Super + N` | Restore last notification (`makoctl`) |
| `Print` / `Shift + Print` | Area screenshot to clipboard / Swappy editor |
| `Super + F1..F3` / `F11..F12` | Volume & brightness (`swayosd-client`) |
| `Super + F9` | Toggle touchpad |
| `Super + Shift + E` | Exit Hyprland |

---

## ☕ Support

If you find this project useful, consider supporting my work on **Ko-fi**:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/abraaolucas)

---

## 📄 License

MIT License — see [LICENSE](LICENSE).
