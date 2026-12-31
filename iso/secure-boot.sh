#!/bin/bash
# Let an image start with Secure Boot on: iso/secure-boot.sh <image.iso> <folder with shimx64.efi and mmx64.efi>
# The firmware starts Fedora's shim, which Microsoft signed. shim starts our boot loader once the person at the computer
# has confirmed the image's certificate. The key is made here, kept in memory and gone when this ends, so nobody can
# sign anything else with it.
set -euo pipefail
iso=$(realpath "$1")
shim=$(realpath "$2")

work=$(mktemp -d "$(dirname "$iso")/secure-boot.XXXXXX")
key=$(mktemp -d /dev/shm/rescape-key.XXXXXX)
trap 'rm -rf "$work" "$key"' EXIT
cert=rescape-linux-installer.cer

openssl req -x509 -newkey rsa:2048 -noenc -sha256 -days 3650 -subj "/CN=Rescape Linux installer $(date +%F)/" \
  -keyout "$key/key.pem" -out "$key/cert.pem" 2>/dev/null
openssl x509 -in "$key/cert.pem" -outform der -out "$work/$cert"
sign() { sbsign --key "$key/key.pem" --cert "$key/cert.pem" --output "$2" "$1"; }

# The second partition is what the firmware starts from. archiso leaves 8 MiB free there for changes like this one.
read -r start size < <(sfdisk --json "$iso" |
  python3 -Ic 'import json, sys; p = json.load(sys.stdin)["partitiontable"]["partitions"][1]; print(p["start"], p["size"])')
esp=$work/esp.img
dd if="$iso" of="$esp" bs=512 skip="$start" count="$size" status=none
kernel=arch/boot/x86_64/vmlinuz-linux-lts
mcopy -i "$esp" ::/EFI/BOOT/BOOTX64.EFI "$work/loader.efi"
mcopy -i "$esp" "::/$kernel" "$work/kernel"
sign "$work/loader.efi" "$work/grubx64.efi" # shim starts the file with this name, whatever it is
sign "$work/kernel" "$work/vmlinuz-linux-lts"
mcopy -o -i "$esp" "$shim/shimx64.efi" ::/EFI/BOOT/BOOTX64.EFI
mcopy -o -i "$esp" "$work/grubx64.efi" "$shim/mmx64.efi" ::/EFI/BOOT/
mcopy -o -i "$esp" "$work/vmlinuz-linux-lts" "::/$kernel"
mcopy -o -i "$esp" "$work/$cert" ::/
mlabel -i "$esp" ::RESCAPE # the name people see when they pick the certificate

# The same files outside that partition, for sticks made by copying files.
xorriso -no_rc -report_about SORRY -indev "$iso" -outdev "$work/new.iso" -padding 0 -boot_image any replay \
  -append_partition 2 C12A7328-F81F-11D2-BA4B-00A0C93EC93B "$esp" \
  -map "$shim/shimx64.efi" /EFI/BOOT/BOOTX64.EFI -map "$work/grubx64.efi" /EFI/BOOT/grubx64.efi \
  -map "$shim/mmx64.efi" /EFI/BOOT/mmx64.efi -map "$work/$cert" "/$cert" -map "$work/vmlinuz-linux-lts" "/$kernel"
mv "$work/new.iso" "$iso"
