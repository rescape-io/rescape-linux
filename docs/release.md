# Release an update

Installed computers get Rescape Linux from a signed package repository: files on the release `arch` of
`rescape-io/rescape-linux` on GitHub. Whoever holds the signing key decides what runs on every one of them, so the key
stays on one person's computer, never on a build machine, in CI or in this repository.

If those files cannot be downloaded, `pacman -Syu` stops on every computer that uses them, Arch's updates included. So
never delete the release or its tag, and keep the GitHub repository public.

## Once: the signing key

Choose a strong passphrase when asked. The key has no expiry date: computers would refuse every update after it.

```bash
gpg --quick-generate-key 'Rescape Linux packages' ed25519 sign never
```

Put the public half into the package:

```bash
fpr=$(gpg --list-keys --with-colons 'Rescape Linux packages' | awk -F: '/^fpr/ {print $10; exit}')
mkdir -p files/keyring
gpg --export "$fpr" >files/keyring/rescape.gpg
echo "$fpr:4:" >files/keyring/rescape-trusted
touch files/keyring/rescape-revoked
```

Back up the private half and the revocation certificate (`~/.gnupg/openpgp-revocs.d/<fingerprint>.rev`) to a USB stick
that you keep offline. Without the backup, a lost computer means installing a new key on every machine by hand.

```bash
gpg --armor --export-secret-keys 'Rescape Linux packages' >/Volumes/<stick>/rescape-signing-key.asc
```

## Once: the package repository

A release holds the files that `pacman` reads. Make it once, with a tag that does not look like a version:

```bash
gh release create arch --repo rescape-io/rescape-linux --latest=false --title 'Package repository' --notes 'Used by pacman. Do not delete.'
```

## Every release

Until version 1, every release is marked as a pre-release on GitHub: pass `--prerelease` to `gh release create`.

1. Raise the version in `PKGBUILD`, the installer and the landing page, and merge that.
2. On an Arch machine, with that commit checked out: `make package`. It builds `rescape-linux`, `rescape-guard` and
   `rescape-secureboot`, which are always published together.
3. Copy its `out/arch` folder to `out/arch` on the computer with the key, on the same commit.
4. Run `tools/publish.sh`. It signs, checks the signatures with the public key, asks, and uploads.
5. On a test machine: `sudo pacman -Syu`.

A published version is never replaced: computers that have it would not fetch the new file. Raise `pkgrel` instead. For a
few seconds during the upload, the package list and its signature do not match, and an update started then fails; the next
try works.

## The installer image

After the steps above, so that a new installation finds the package repository. On an Arch x86_64 machine, with the same
commit checked out, run `make iso`. Copy the `.iso`, the three packages and `SHA256SUMS` from `out/` to `out/` on the computer
with the key. Check that the copy arrived whole, then sign the list, so that people can tell our image from someone else's:

```bash
(cd out && shasum -a 256 -c SHA256SUMS) && gpg --local-user "$(cut -d: -f1 files/keyring/rescape-trusted)" --output out/SHA256SUMS.sig --detach-sign out/SHA256SUMS
```

```bash
gpgv --keyring "$PWD/files/keyring/rescape.gpg" out/SHA256SUMS.sig out/SHA256SUMS
```

Then publish them as the version's release, for example:

```bash
gh release create v0.3.0 --repo rescape-io/rescape-linux --prerelease --title 'Rescape Linux 0.3.0' out/*.iso out/*.pkg.tar.zst out/SHA256SUMS out/SHA256SUMS.sig
```

Publishing it also publishes the website, whose download links name the new version. GitHub takes files up to 2 GiB.

## The Raspberry Pi image

On Arch Linux ARM (aarch64), with the same commit checked out, run `make pi-image`. Copy the `.img.xz` and its
`.sha256` from `out/` and add them to the version's release. Publish it only once that image has passed the trial in
[raspberry-pi.md](raspberry-pi.md) on a real Pi 4. The 0.4.0 pre-release is an exception: it was published without the trial,
and says so. A release without a new Pi image leaves the site's Pi links at the last version that has one; Pis in use
still get the update through `pacman`.

## If the key leaks

Sign a last release that brings a new key and names the old one in `files/keyring/rescape-revoked`, then tell people to
check that they got it. If you cannot, delete the files from the release: updates stop until each computer runs
`sudo rescape-setup --no-updates`, which is better than installing someone else's package.
