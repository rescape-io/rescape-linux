#!/bin/bash
# Rehearse an Arch update on a test VM: reset it, move it to one day of Arch's archive, update to another, restart, log
# in through the login screen and check that the desktop works. Exit status 0 means every check passed.
#
#   PVE=root@<proxmox> VMID=<id> GUEST=root@<vm> tools/rehearse.sh FROM TO [fault]
#
# FROM and TO are dates, as 2026/12/15. FROM may be "-" to keep what the VM has. A fault breaks the updated system on
# purpose, to see that the checks notice: no-wallpaper, no-greetd or no-images (no picture loads).
#
# The VM needs: Rescape Linux installed, one user, a US keyboard, the first apps downloaded, root SSH with a key, and a
# Proxmox snapshot of that state named "base" (SNAPSHOT=... for another name). It is rolled back to it at every run.

# Much of what goes over ssh is meant to expand on the other side (SC2016), and the rest here before it is sent (SC2029).
# shellcheck disable=SC2016,SC2029
set -uo pipefail

usage() { sed -n '2,/^$/p' "$0" | sed '/^$/d; s/^# \{0,1\}//' >&2; exit 2; }
[[ $# -eq 2 || $# -eq 3 ]] || usage
[[ -n ${PVE:-} && -n ${VMID:-} && -n ${GUEST:-} ]] || usage
from=$1 to=$2 fault=${3:-}
date_re='^[0-9]{4}/[0-9]{2}/[0-9]{2}$'
[[ $from == - || $from =~ $date_re ]] || usage
[[ $to =~ $date_re ]] || usage
[[ $fault == "" || $fault == no-wallpaper || $fault == no-greetd || $fault == no-images ]] || usage

mirror='https://geo.mirror.pkgbuild.com/$repo/os/$arch'
archive='https://archive.archlinux.org/repos'
failures=0
started=$SECONDS

say() { printf '%s\n' "$*"; }
die() { say "BROKEN RUN: $*" >&2; exit 2; }
pass() { say "ok    $*"; }
fail() { say "FAIL  $*"; failures=$((failures + 1)); }
check() { # name, command...
  local name=$1
  shift
  if "$@" >/dev/null 2>&1; then pass "$name"; else fail "$name"; fi
}

ssh_opts=(-o BatchMode=yes -o ConnectTimeout=5 -o LogLevel=ERROR
  # A rolled back VM keeps its host key, but the lab VM is disposable and may be rebuilt.
  -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null)
pve() { ssh "${ssh_opts[@]}" "$PVE" "$@"; }
guest() { ssh "${ssh_opts[@]}" "$GUEST" "$@"; }

# Run a command inside the user's graphical session.
in_session() {
  guest "u=$user; id=\$(id -u \$u); w=\$(cd /run/user/\$id && ls -d wayland-[0-9] | head -n 1)
    runuser -u \$u -- env XDG_RUNTIME_DIR=/run/user/\$id WAYLAND_DISPLAY=\$w \
      DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/\$id/bus $*"
}

wait_for() { # seconds, command...
  local until=$((SECONDS + $1))
  shift
  while ((SECONDS < until)); do
    "$@" >/dev/null 2>&1 && return 0
    sleep 3
  done
  return 1
}

# Types lower-case letters and digits, then Enter, on the VM's keyboard.
type_line() {
  local i keys=''
  for ((i = 0; i < ${#1}; i++)); do keys+="${1:i:1} "; done
  pve "for k in $keys ret; do qm sendkey $VMID \$k; sleep 0.1; done"
}

set_date() {
  guest "printf '%s\n' 'CacheServer = $mirror' 'Server = $archive/$1/\$repo/os/\$arch' >/etc/pacman.d/mirrorlist"
}

reboot_guest() {
  local boot
  boot=$(guest cat /proc/sys/kernel/random/boot_id) || return 1
  guest systemctl reboot || true
  wait_for 300 sh -c "n=\$(ssh ${ssh_opts[*]} $GUEST cat /proc/sys/kernel/random/boot_id) && [ \"\$n\" != $boot ]"
}

# Everything the checks look at, after a restart.
checks() {
  wait_for 120 guest 'pgrep -x regreet' || { fail "login screen appears"; return; }
  pass "login screen appears"
  # The process is there well before the password field takes keys. Type again if nothing came of it.
  for _ in 1 2; do
    sleep 30
    type_line "$password"
    wait_for 45 guest "pgrep -u $user -x wayfire" && break
  done
  guest "pgrep -u $user -x wayfire" >/dev/null || { fail "typed login reaches the desktop"; return; }
  pass "typed login reaches the desktop"
  sleep 20

  check "panel is running" guest "pgrep -u $user -x xfce4-panel"
  # xfdesktop from 0.4.0 on, swaybg before it.
  check "wallpaper is running" guest "pgrep -u $user -x 'xfdesktop|swaybg'"

  in_session systemd-run --user --collect thunar >/dev/null 2>&1
  in_session systemd-run --user --collect xfce4-terminal >/dev/null 2>&1
  in_session systemd-run --user --collect flatpak run org.gnome.TextEditor >/dev/null 2>&1
  sleep 20
  check "file manager opens" guest "pgrep -u $user -i -x thunar"
  check "terminal opens" guest "pgrep -u $user -x xfce4-terminal"
  check "a Flatpak app opens" in_session "flatpak ps --columns=application | grep -qx org.gnome.TextEditor"

  # A black or one-colour screen has a handful of colours; a desktop has thousands.
  local colours
  colours=$(in_session grim -t ppm - 2>/dev/null | guest 'tail -c +20 | od -An -v -tx1 -w3 | sort -u | wc -l')
  if ((${colours:-0} >= 100)); then pass "screen is not blank ($colours colours)"; else fail "screen is blank (${colours:-0} colours)"; fi

  # gtklock detaches; without Type=forking systemd-run ends it with its parent.
  in_session systemd-run --user --collect -p Type=forking rescape-lock >/dev/null 2>&1
  if wait_for 30 guest "pgrep -u $user -x gtklock"; then
    sleep 5
    type_line "$password"
    if wait_for 30 guest "! pgrep -u $user -x gtklock"; then pass "lock and unlock"; else fail "unlock"; fi
  else
    fail "lock screen appears"
  fi
}

failed_units() {
  guest "systemctl --failed --plain --no-legend | awk '{print \$1}'
    systemctl --user --machine=$user@ --failed --plain --no-legend 2>/dev/null | awk '{print \"user:\" \$1}'" | sort
}

say "Rehearsal $from -> $to ${fault:+with fault $fault}"
pve "qm rollback $VMID ${SNAPSHOT:-base} && { qm status $VMID | grep -q running || qm start $VMID; }" >/dev/null ||
  die "could not reset VM $VMID"
wait_for 300 guest true || die "no SSH to $GUEST"
user=$(guest "getent passwd | awk -F: '\$3 >= 1000 && \$3 < 60000 {print \$1}'")
[[ $user =~ ^[a-z_][a-z0-9_-]*$ ]] || die "the VM needs exactly one user"
# For this run only, on a VM that is thrown away.
password=t$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')
printf '%s:%s\n' "$user" "$password" | guest chpasswd || die "could not set the test password"

# A day the archive does not have says nothing about the update.
for day in "${from#-}" "$to"; do
  [[ -z $day ]] || guest "curl -sfI -o /dev/null $archive/$day/core/os/x86_64/core.db" ||
    die "the archive has no $day, or cannot be reached"
done
if [[ $from != - ]]; then
  set_date "$from" || die "could not set the date"
  # Downgrades too: only in the lab, to build the starting point. Ours stay as they are: they are not part of Arch's
  # day, and the published ones may be older than those under test.
  guest 'pacman -Syyuu --ignore rescape-linux,rescape-guard --noconfirm --noprogressbar' >/dev/null || die "could not build the system of $from"
  reboot_guest || die "the system of $from did not come back"
fi
baseline=$(failed_units)

set_date "$to" || die "could not set the date"
if guest 'pacman -Sy --noconfirm --needed archlinux-keyring && pacman -Su --noconfirm --noprogressbar' >/dev/null; then
  pass "update installs"
else
  fail "update installs"
  say "1 failed, $((SECONDS - started)) s"
  exit 1
fi
check "package database is consistent" guest 'pacman -Dk'
# ls fails when one of the two wallpaper programs is absent, as one always is.
check "no missing libraries" guest 'cd /usr/bin; files=$(ls wayfire xfce4-panel xfdesktop swaybg thunar \
  xfce4-terminal gtklock regreet /usr/lib/wayfire/*.so 2>/dev/null); [ -n "$files" ] && ! ldd $files | grep "not found"'

case $fault in
  no-wallpaper) guest 'pacman -Rdd --noconfirm $(pacman -Qq xfdesktop swaybg 2>/dev/null)' >/dev/null ||
    die "could not remove the wallpaper program" ;;
  no-greetd) guest 'systemctl disable greetd.service' >/dev/null 2>&1 || die "could not disable greetd" ;;
  # The symptom of the login permission bug: no picture can be decoded.
  no-images) guest 'test -d /usr/lib/glycin-loaders && rm -rf /usr/lib/glycin-loaders' || die "could not remove the loaders" ;;
esac

if reboot_guest; then
  pass "restarts"
  checks
  new=$(comm -13 <(echo "$baseline") <(failed_units))
  if [[ -z $new ]]; then pass "no newly failed units"; else fail "newly failed units: $(echo "$new" | paste -sd' ')"; fi
else
  fail "restarts"
fi

say "$failures failed, $((SECONDS - started)) s"
((failures == 0))
