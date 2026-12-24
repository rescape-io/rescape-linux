# `make iso` needs an Arch x86_64 machine with sudo.
.PHONY: iso package
iso:
	iso/build.sh
# The package and its list, to publish as an update (docs/release.md). Needs any Arch machine.
package:
	tools/build-repo.sh
