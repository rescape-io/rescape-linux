# shellcheck shell=bash disable=SC2034
# archiso profile. UEFI only; secure-boot.sh signs the finished image for Secure Boot.
iso_name="rescape-linux"
iso_label="RESCAPE_$(date +%Y%m)"
iso_publisher="Rescape <https://rescape.io>"
iso_application="Rescape Linux installer"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso')
bootmodes=('uefi.systemd-boot')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '15' '-b' '1M')
file_permissions=(
  ["/etc/sudoers.d/rescape-live"]="0:0:440"
  ["/usr/local/bin/rescape-install"]="0:0:755"
  ["/usr/local/bin/rescape-lock"]="0:0:755"
  ["/usr/local/bin/rescape-restart"]="0:0:755"
  ["/usr/share/rescape-live/finish.sh"]="0:0:755"
)
