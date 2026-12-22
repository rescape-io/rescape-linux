#!/usr/bin/env bash
# Set up the proof-of-concept desktop on a plain Arch install in the test VM.
# Run as the normal user from the repository root, then log in on the VM console and run: wayfire -c ~/wayfire-proof.ini
set -euo pipefail

# This overwrites files in ~/.config, so it only runs inside a virtual machine.
if [[ $(systemd-detect-virt) != kvm || ! -f /etc/arch-release || $EUID -eq 0 ]]; then
  echo "Run this as a normal user on Arch Linux inside the test VM." >&2
  exit 1
fi
cd "$(dirname "$0")/.."

sudo pacman -Syu --needed wayfire labwc xfce4-panel xfce4-docklike-plugin xfce4-whiskermenu-plugin \
  xfce4-clipman-plugin xfce4-pulseaudio-plugin xfce4-notifyd xfce4-settings xfce4-terminal thunar \
  gtklock swayidle swaybg grim slurp flatpak xdg-desktop-portal-gtk xdg-desktop-portal-wlr \
  pipewire pipewire-pulse wireplumber orchis-theme papirus-icon-theme ttf-jetbrains-mono mesa

config=~/.config
share=~/.local/share
mkdir -p "$config"/{xfce4/xfconf/xfce-perchannel-xml,xfce4/panel,gtk-3.0,gtklock,xdg-desktop-portal} \
  "$share"/{icons,fonts,backgrounds}

cp files/config/xfce4/{xfce4-panel,xsettings,xfce4-notifyd}.xml "$config"/xfce4/xfconf/xfce-perchannel-xml/
cp files/config/xfce4/docklike-2.rc "$config"/xfce4/panel/
cp files/themes/gtk-dark.css "$config"/gtk-3.0/gtk.css
cp files/themes/gtklock-dark.css "$config"/gtklock/style.css
cp -r files/icons/Rescape-Dark files/icons/Rescape-Light "$share"/icons/
cp files/fonts/*.ttf "$share"/fonts/
cp files/wallpapers/*.jpg "$share"/backgrounds/
# The theme files point at system paths that only the package will create.
sed -i "s#file:///usr/share/backgrounds/rescape-#file://$share/backgrounds/#; s#/usr/share/rescape-linux/brand/#$PWD/files/brand/#" \
  "$config"/gtklock/style.css
printf '[preferred]\ndefault=gtk\norg.freedesktop.impl.portal.ScreenCast=wlr\norg.freedesktop.impl.portal.Screenshot=wlr\n' \
  >"$config"/xdg-desktop-portal/portals.conf
cp proof/wayfire.ini ~/wayfire-proof.ini

flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install --user -y flathub org.gnome.TextEditor
echo "Done. Log in on the VM console and run: wayfire -c ~/wayfire-proof.ini"
