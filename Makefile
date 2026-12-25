# `make iso` needs an Arch x86_64 machine with sudo.
.PHONY: iso package pi-image
iso:
	iso/build.sh
# The Raspberry Pi SD card image. Needs Arch Linux ARM on aarch64 with sudo.
pi-image:
	pi/build.sh
# The package and its list, to publish as an update (docs/release.md). Needs any Arch machine.
package:
	tools/build-repo.sh
