import ipaddress
import platform
import re
import socket
import subprocess


_HOST_PATTERN = re.compile(
    r"^(?=.{1,253}$)(?!-)"
    r"(?:[A-Za-z0-9-]{1,63}\.)*"
    r"[A-Za-z0-9-]{1,63}$"
)


def _validate_host(host: str) -> str:
    host = host.strip()

    if not host:
        raise ValueError("Host or IP address is required.")

    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass

    if not _HOST_PATTERN.fullmatch(host):
        raise ValueError("Invalid hostname or IP address.")

    return host


def analyze_ip(ip_value: str) -> dict:
    try:
        ip = ipaddress.ip_address(
            ip_value.strip()
        )
    except ValueError:
        raise ValueError(
            "Enter a valid IPv4 or IPv6 address."
        )

    return {
        "address": str(ip),
        "version": f"IPv{ip.version}",
        "private": ip.is_private,
        "global": ip.is_global,
        "loopback": ip.is_loopback,
        "multicast": ip.is_multicast,
        "reserved": ip.is_reserved,
        "link_local": ip.is_link_local,
    }


def calculate_subnet(
    network_value: str
) -> dict:
    try:
        network = ipaddress.ip_network(
            network_value.strip(),
            strict=False
        )
    except ValueError:
        raise ValueError(
            "Enter a valid network such as 192.168.10.0/24."
        )

    total_addresses = network.num_addresses

    if network.version == 4:
        if network.prefixlen <= 30:
            usable_hosts = max(
                total_addresses - 2,
                0
            )

            first_host = str(
                network.network_address + 1
            )

            last_host = str(
                network.broadcast_address - 1
            )

        else:
            usable_hosts = total_addresses
            first_host = str(
                network.network_address
            )
            last_host = str(
                network.broadcast_address
            )

        subnet_mask = str(
            network.netmask
        )

        wildcard_mask = str(
            network.hostmask
        )

        broadcast = str(
            network.broadcast_address
        )

    else:
        usable_hosts = total_addresses
        first_host = str(
            network.network_address
        )

        last_host = str(
            network.network_address
            + total_addresses
            - 1
        )

        subnet_mask = str(
            network.netmask
        )

        wildcard_mask = "N/A"
        broadcast = "N/A"

    return {
        "network": str(network.network_address),
        "prefix": network.prefixlen,
        "subnet_mask": subnet_mask,
        "wildcard_mask": wildcard_mask,
        "broadcast": broadcast,
        "total_addresses": total_addresses,
        "usable_hosts": usable_hosts,
        "first_host": first_host,
        "last_host": last_host,
        "ip_version": f"IPv{network.version}",
    }


def dns_lookup(host: str) -> dict:
    host = _validate_host(
        host
    )

    try:
        records = socket.getaddrinfo(
            host,
            None
        )
    except socket.gaierror as error:
        raise ValueError(
            f"DNS lookup failed: {error}"
        )

    addresses = sorted(
        {
            record[4][0]
            for record in records
        }
    )

    return {
        "host": host,
        "addresses": addresses,
        "count": len(addresses),
    }


def ping_host(
    host: str,
    count: int = 4
) -> dict:
    host = _validate_host(
        host
    )

    count = min(
        max(
            int(count),
            1
        ),
        6
    )

    if platform.system().lower() == "windows":
        command = [
            "ping",
            "-n",
            str(count),
            "-w",
            "2000",
            host,
        ]
    else:
        command = [
            "ping",
            "-c",
            str(count),
            "-W",
            "2",
            host,
        ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20,
            shell=False
        )
    except subprocess.TimeoutExpired:
        raise ValueError(
            "Ping test timed out."
        )

    output = (
        result.stdout
        or result.stderr
        or "No output returned."
    )

    return {
        "host": host,
        "reachable": result.returncode == 0,
        "return_code": result.returncode,
        "output": output.strip(),
    }
