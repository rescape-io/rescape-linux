# Security policy

## Report a problem

Please do not describe a security problem in a public issue or pull request.

Open the [Security tab](https://github.com/rescape-io/rescape-linux/security) of this repository and choose **Report a
vulnerability**. Only the maintainers see it. If that button is missing, open an
[issue](https://github.com/rescape-io/rescape-linux/issues/new) that says only that you have a security report, and we
will arrange a private way to send it.

Tell us the version, what someone could do with the problem, and the steps that show it. Leave out passwords, keys and
other people's data.

## Which versions get fixes

The newest release only. Rescape Linux is a pre-release, and a fix comes as an update: `sudo pacman -Syu`.

## What we want to hear about

- Getting administrator rights without an administrator's password, for example through the Security app.
- Getting past the login screen or the lock screen.
- A computer accepting an update from us that our key did not sign.
- The Security app showing **Good** for something that is not.
- A password, key or token in this repository, a package or an image.
- A default of ours that opens a computer to the network.

## What belongs elsewhere

Most of the system is Arch Linux's packages, unchanged. Report a hole in one of them to
[Arch](https://security.archlinux.org) or to the program's own project. Tell us too if our settings make it worse.

These are known limits, not holes:

- Without disk encryption, someone who has the computer in their hands can read and change what is on it.
- An administrator can change anything, our checks included.
- The Security app checks settings. It does not detect a break-in ([what it is not](docs/guard.md#what-it-is-not)).
