"""Whether something stands between the network and this computer."""

import xml.etree.ElementTree as ElementTree

from ..result import ADVICE, GOOD, PROBLEM, Result
from ..system import CheckError

OTHERS = ("ufw.service", "nftables.service", "iptables.service", "ip6tables.service")
# Zones that virtual machines and containers make for their own private networks.
PRIVATE_ZONES = ("libvirt", "libvirt-routed", "docker")


def other_firewall(system):
    for unit in OTHERS:
        if system.run(["systemctl", "is-enabled", "--quiet", unit])[0] == 0:
            return unit.removesuffix(".service")
    return ""


def masked(system):
    return system.run(["systemctl", "is-enabled", "firewalld.service"])[1].strip().startswith("masked")


def check(system):
    if system.run(["systemctl", "is-active", "--quiet", "firewalld.service"])[0] != 0:
        other = other_firewall(system)
        if other:
            return Result("firewall", ADVICE, "Another firewall is in charge",
                          f"{other} is turned on. Rescape Guard cannot check what it lets in.")
        if masked(system):
            return Result("firewall", ADVICE, "The firewall was turned off on purpose",
                          "firewalld is masked. To allow it again: sudo systemctl unmask firewalld", notify=False)
        return Result("firewall", PROBLEM, "The firewall is off",
                      "Other computers on the network can reach every service on this one.",
                      "firewall-on", "Turn on")
    extra = sorted(extra_openings(system))
    if extra:
        return Result("firewall", ADVICE, "The firewall lets in more than usual",
                      f"Also allowed in: {', '.join(extra)}. Keep what you use, such as printing or file sharing.")
    return Result("firewall", GOOD, "Firewall", "On, and only the usual connections are let in.")


def usual_services(system):
    try:
        root = ElementTree.fromstring(system.read("/usr/lib/firewalld/zones/public.xml"))
    except ElementTree.ParseError:
        raise CheckError("the firewall's public zone cannot be read") from None
    return {service.get("name") for service in root.findall("service")}


def zones(system):
    found = {system.output(["firewall-cmd", "--get-default-zone"]).strip()}
    for line in system.output(["firewall-cmd", "--get-active-zones"]).splitlines():
        if line and not line[0].isspace():
            found.add(line.split()[0])
    return found - set(PRIVATE_ZONES) - {""}


def extra_openings(system):
    usual = usual_services(system)
    extra = set()
    for zone in zones(system):
        if zone == "trusted":
            extra.add("everything (zone trusted)")
            continue
        services = system.output(["firewall-cmd", f"--zone={zone}", "--list-services"]).split()
        ports = system.output(["firewall-cmd", f"--zone={zone}", "--list-ports"]).split()
        extra.update(set(services) - usual)
        extra.update(ports)
    return extra
