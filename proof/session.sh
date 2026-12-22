#!/usr/bin/env bash
# Start the proof session. pam_systemd gives logins an ambient capability (CAP_WAKE_ALARM) that Wayfire passes on to
# its children. bwrap refuses to start with it, so no icon or image loads: the panel and lock screen crash and the
# wallpaper stays black. Drop it before Wayfire starts.
exec setpriv --inh-caps=-all --ambient-caps=-all wayfire -c "$HOME/wayfire-proof.ini" "$@"
