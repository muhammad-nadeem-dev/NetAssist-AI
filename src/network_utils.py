import ipaddress
import re


def classify_ip_address(
    ip_value: str
) -> dict:

    try:
        ip = ipaddress.ip_address(
            ip_value.strip()
        )

        return {
            "valid": True,
            "version": ip.version,
            "private": ip.is_private,
            "loopback": ip.is_loopback,
            "multicast": ip.is_multicast,
            "reserved": ip.is_reserved
        }

    except ValueError:
        return {
            "valid": False,
            "error": "Invalid IP address"
        }


def extract_ipv4_addresses(
    text: str
) -> list[str]:

    pattern = (
        r"\b(?:"
        r"(?:25[0-5]|2[0-4]\d|1?\d?\d)"
        r"\.){3}"
        r"(?:25[0-5]|2[0-4]\d|1?\d?\d)"
        r"\b"
    )

    matches = re.findall(
        pattern,
        text
    )

    unique_ips = []

    for ip_value in matches:
        if ip_value not in unique_ips:
            unique_ips.append(
                ip_value
            )

    return unique_ips


def detect_common_network_signals(
    text: str
) -> dict:

    lowered = text.lower()

    signals = {
        "mentions_dns": any(
            keyword in lowered
            for keyword in (
                "dns",
                "nslookup",
                "name resolution"
            )
        ),

        "mentions_dhcp": any(
            keyword in lowered
            for keyword in (
                "dhcp",
                "lease",
                "169.254"
            )
        ),

        "mentions_vlan": any(
            keyword in lowered
            for keyword in (
                "vlan",
                "trunk",
                "access port"
            )
        ),

        "mentions_routing": any(
            keyword in lowered
            for keyword in (
                "route",
                "routing",
                "gateway",
                "ospf"
            )
        ),

        "mentions_acl": any(
            keyword in lowered
            for keyword in (
                "acl",
                "access-list",
                "deny",
                "permit"
            )
        ),

        "mentions_interface_down": any(
            keyword in lowered
            for keyword in (
                "administratively down",
                "line protocol is down",
                "interface down"
            )
        )
    }

    return signals


def suggest_basic_diagnostics(
    symptom_text: str
) -> list[str]:

    lowered = symptom_text.lower()

    commands = [
        "ipconfig /all",
        "ping 127.0.0.1",
        "ping <default-gateway>",
        "ping 8.8.8.8",
        "nslookup google.com"
    ]

    if "cisco" in lowered or "router" in lowered or "switch" in lowered:
        commands.extend(
            [
                "show ip interface brief",
                "show interfaces",
                "show ip route",
                "show running-config"
            ]
        )

    if "vlan" in lowered:
        commands.extend(
            [
                "show vlan brief",
                "show interfaces trunk"
            ]
        )

    if "ospf" in lowered:
        commands.extend(
            [
                "show ip ospf neighbor",
                "show ip ospf interface"
            ]
        )

    if "dhcp" in lowered:
        commands.extend(
            [
                "ipconfig /release",
                "ipconfig /renew"
            ]
        )

    return list(
        dict.fromkeys(
            commands
        )
    )
