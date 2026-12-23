# `make iso` needs an Arch x86_64 machine with sudo.
.PHONY: iso
iso:
	iso/build.sh
