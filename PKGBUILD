# shellcheck shell=bash
# Built from this checkout: run `makepkg -si` in the repository root.
pkgbase=rescape-linux
pkgname=(rescape-linux rescape-guard)
pkgver=0.4.1
pkgrel=1
pkgdesc="Rescape Linux: an Xfce desktop on Wayfire"
arch=(any)
license=('custom')
options=(!strip)
# The dependencies, here so that tools/check-packages.sh can read them.
_desktop=(wayfire labwc xfce4-panel xfce4-docklike-plugin xfce4-whiskermenu-plugin xfce4-clipman-plugin
  xfce4-pulseaudio-plugin pavucontrol xfce4-notifyd xfce4-settings xfce4-terminal thunar
  greetd greetd-regreet cage gtklock swayidle xfdesktop kanshi grim slurp brightnessctl
  networkmanager network-manager-applet firewalld polkit-gnome pipewire pipewire-pulse wireplumber rtkit
  libnotify xfce4-power-manager power-profiles-daemon upower bluez blueman
  gnome-keyring gvfs thunar-volman tumbler xdg-user-dirs xorg-xwayland
  flatpak gnome-software fwupd xdg-desktop-portal-gtk xdg-desktop-portal-wlr
  orchis-theme papirus-icon-theme capitaine-cursors ttf-jetbrains-mono noto-fonts mesa pacman-contrib)
_guard=(python python-gobject gtk3 polkit pacman-contrib fakeroot bubblewrap libnotify)

package_rescape-linux() {
  depends=("rescape-guard=$pkgver-$pkgrel" "${_desktop[@]}")
  install=rescape-linux.install
  backup=(etc/UPower/UPower.conf.d/50-rescape.conf)
  cd "$startdir"
  local share="$pkgdir/usr/share" f t
  install -Dm755 -t "$pkgdir/usr/bin" bin/*
  install -d "$share"/{rescape-linux,themes,icons,backgrounds/rescape,fonts/rescape,applications,wayland-sessions}
  cp -R files/xdg files/brand files/greetd files/pacman "$share/rescape-linux/"
  install -m644 files/wayfire/wayfire.ini files/themes/gtklock-*.css files/themes/gtk4-*.css files/themes/*-themerc "$share/rescape-linux/"
  for t in Dark Light; do
    f="$share/themes/Rescape-$t/gtk-3.0/gtk.css"
    install -d "${f%/*}"
    printf '@import url("file:///usr/share/themes/Orchis-%s/gtk-3.0/gtk.css");\n' "$t" >"$f"
    cat "files/themes/tokens-${t,,}.css" files/themes/common.css >>"$f"
    {
      echo "/* Managed by rescape-theme. Delete this line to keep your own edits. */"
      sed 's/@define-color /@define-color rs_/' "files/themes/tokens-${t,,}.css"
      cat files/themes/panel.css
    } >"$share/rescape-linux/gtk3-${t,,}.css"
    # For Flatpak apps, which cannot see Orchis: the same colours on the theme that is built into GTK.
    f=
    [ "$t" = Light ] || f=-dark
    {
      echo "/* Managed by rescape-theme. Delete this line to keep your own edits. */"
      echo "@import url(\"resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained$f.css\");"
      cat "files/themes/tokens-${t,,}.css" files/themes/common.css
    } >"$share/rescape-linux/flatpak-gtk3-${t,,}.css"
  done
  cp -R files/icons/Rescape-Dark files/icons/Rescape-Light "$share/icons/"
  # The blurred lock screen pictures are kept apart, so that they are not offered as wallpapers.
  for f in files/wallpapers/*.jpg; do
    case $f in
      *-lock.jpg) install -Dm644 -t "$share/rescape-linux/lock" "$f" ;;
      *) install -m644 -t "$share/backgrounds/rescape" "$f" ;;
    esac
  done
  install -m644 -t "$share/fonts/rescape" files/fonts/*.ttf
  install -Dm644 files/fonts/OFL.txt "$share/licenses/rescape-linux/PlusJakartaSans-OFL.txt"
  install -Dm644 -t "$share/pacman/keyrings" files/keyring/*
  install -m644 -t "$share/applications" files/session/rescape-theme-toggle.desktop files/session/rescape-update.desktop
  install -m644 -t "$share/wayland-sessions" files/session/rescape.desktop files/session/rescape_labwc.desktop
  install -Dm644 -t "$share/rescape-linux/data/applications" files/hidden/* files/applications/*
  install -Dm644 -t "$pkgdir/usr/lib/systemd/user" files/units/*
  install -Dm644 -t "$pkgdir/usr/lib/systemd/system" files/system/*
  install -Dm644 -t "$pkgdir/usr/lib/systemd/logind.conf.d" files/logind/*
  install -Dm644 -t "$pkgdir/usr/lib/udev/rules.d" files/udev/*
  # UPower reads drop-ins only from /etc.
  install -Dm644 -t "$pkgdir/etc/UPower/UPower.conf.d" files/upower/*
  install -Dm644 files/greetd/greetd-nocaps.conf "$pkgdir/usr/lib/systemd/system/greetd.service.d/rescape.conf"
}

# The security check. Everything it needs is in guard/, which imports nothing from the desktop.
package_rescape-guard() {
  pkgdesc="Rescape Guard: a light security check for home users"
  depends=("${_guard[@]}")
  optdepends=('firewalld: the firewall check' 'flatpak: app updates and sources' 'clamav: the malware scan')
  install=guard/rescape-guard.install

  cd "$startdir/guard"
  local lib="$pkgdir/usr/lib/rescape-guard" units="$pkgdir/usr/lib/systemd/user" module
  for module in rescape_guard/*.py rescape_guard/checks/*.py; do
    install -Dm644 "$module" "$lib/$module"
  done
  install -m755 -t "$lib" files/helpers/*
  install -Dm755 -t "$pkgdir/usr/bin" bin/*
  install -Dm644 -t "$pkgdir/usr/lib/systemd/system" files/system/*
  install -Dm644 -t "$units" files/user/*
  # Watch in every desktop session, and look once at login: the file may have changed while nobody was there.
  install -d "$units/graphical-session.target.wants"
  ln -s ../rescape-guard-notify.path ../rescape-guard-notify.service "$units/graphical-session.target.wants/"
  install -Dm644 -t "$pkgdir/usr/share/polkit-1/actions" files/polkit/*
  install -Dm644 -t "$pkgdir/usr/lib/sysctl.d" files/sysctl/*
  install -Dm644 -t "$pkgdir/usr/share/applications" files/applications/*
}
