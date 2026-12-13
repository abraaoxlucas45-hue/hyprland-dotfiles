#!/usr/bin/env bash
# install.sh — Install Hyprland 0.57 Lua + Waybar + Mako + Wofi + Kitty dotfiles
# Safely backs up existing configs to ~/.config/dotfiles-backup-<timestamp>/ before copying.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
BACKUP_DIR="${CONFIG_DIR}/dotfiles-backup-$(date +%Y%m%d-%H%M%S)"
TARGETS=(hypr waybar mako wofi kitty)

echo "==> Backing up existing configs to ${BACKUP_DIR}..."
mkdir -p "$BACKUP_DIR"
for dir in "${TARGETS[@]}"; do
  if [ -e "${CONFIG_DIR}/${dir}" ]; then
    cp -a "${CONFIG_DIR}/${dir}" "${BACKUP_DIR}/${dir}"
  fi
done

echo "==> Installing dotfiles into ${CONFIG_DIR}..."
for dir in "${TARGETS[@]}"; do
  mkdir -p "${CONFIG_DIR}/${dir}"
  cp -a "${REPO_DIR}/config/${dir}/." "${CONFIG_DIR}/${dir}/"
done

chmod +x "${CONFIG_DIR}/hypr/atlas-menu" \
         "${CONFIG_DIR}/hypr/UserScripts/atlas-wall.py" \
         "${CONFIG_DIR}/waybar/notifications.py" \
         "${CONFIG_DIR}/waybar/updates.py"

echo "==> Done! Log out and select Hyprland (or run 'hyprctl reload')."
