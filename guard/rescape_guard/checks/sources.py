"""Where the computer's software comes from."""

from ..result import ADVICE, GOOD, PROBLEM, UNKNOWN, Result

KNOWN_REPOSITORIES = {
    "core", "extra", "multilib", "core-testing", "extra-testing", "multilib-testing",
    "rescape",
    # Arch Linux ARM and Asahi Alarm (Apple Silicon).
    "alarm", "aur", "asahi-alarm",
}
RELAXED = ("PackageNever", "PackageOptional", "PackageTrustAll")
# Ours. Built from source they are in no repository.
OURS = {"rescape-linux", "rescape-guard"}


def check(system):
    repositories = system.output(["pacman-conf", "--repo-list"]).split()
    relaxed = [name for name in repositories
               if set(system.output(["pacman-conf", f"--repo={name}", "SigLevel"]).split()) & set(RELAXED)]
    if set(system.output(["pacman-conf", "SigLevel"]).split()) & set(RELAXED):
        relaxed.append("all packages")
    if relaxed:
        return Result("sources", PROBLEM, "Software is installed without checking signatures",
                      f"Signature checks are relaxed for: {', '.join(relaxed)}. See /etc/pacman.conf.")
    unverified = unverified_remotes(system)
    if unverified:
        return Result("sources", PROBLEM, "Apps are installed without checking signatures",
                      f"These Flatpak sources are not verified: {', '.join(unverified)}.")

    notes = []
    unknown = sorted(set(repositories) - KNOWN_REPOSITORIES)
    if unknown:
        notes.append(f"extra package sources: {', '.join(unknown)}")
    lists = package_lists(system, repositories)
    # pacman -Qm prints nothing and fails when there are none.
    foreign = sorted(set(system.run(["pacman", "-Qmq", "--dbpath", lists])[1].split()) - OURS) if lists else []
    if foreign:
        shown = ", ".join(foreign[:5]) + (f" and {len(foreign) - 5} more" if len(foreign) > 5 else "")
        notes.append(f"packages from outside the repositories, which do not get updates: {shown}")
    if notes:
        return Result("sources", ADVICE, "Software from other places", f"This computer has {'; '.join(notes)}.",
                      notify=False)
    if not lists:
        return Result("sources", UNKNOWN, "Software sources",
                      "The package lists have not been downloaded yet. Updating the computer downloads them.")
    return Result("sources", GOOD, "Software sources", "Only signed software from the usual places.")


def package_lists(system, repositories):
    """The database folder that has every repository's list, or None. A new installation has none, and pacman then
    calls every package foreign. The update check downloads a copy."""
    own = system.output(["pacman-conf", "DBPath"]).strip().rstrip("/")
    for folder in (own, f"{system.state_dir}/checkup-db"):
        if all(system.exists(f"{folder}/sync/{name}.db") for name in repositories):
            return folder
    return None


def unverified_remotes(system):
    if not system.exists("/usr/bin/flatpak"):
        return []
    remotes = []
    for line in system.output(["flatpak", "remotes", "--system", "--columns=name,options"]).splitlines():
        fields = line.split()
        if len(fields) > 1 and "no-gpg-verify" in fields[1].split(","):
            remotes.append(fields[0])
    return remotes
