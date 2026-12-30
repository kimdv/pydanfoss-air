"""Direct UDP identification of a Danfoss Air CCM."""

import math
import socket
from dataclasses import dataclass, field
from ipaddress import IPv4Address
from typing import Optional


@dataclass(frozen=True)
class CCMIdentity:
    """A standard reply contains no serial number."""

    ccm_product_code: int
    ccm_serial: Optional[int] = field(repr=False)


# Request division, brand, product and CCM serial (fields 17, 18, 19, 22).
_REQUEST = bytes.fromhex("0c 00 40 0011 0012 0013 0016")


def identify_ccm(host: str, *, timeout: float = 2.0) -> CCMIdentity:
    """Query one IPv4 address. Invalid or unsupported replies raise ValueError.

    Socket errors, including timeouts, propagate to the caller.
    """
    address = IPv4Address(host)
    if address.is_multicast or address.is_unspecified or address.is_reserved:
        raise ValueError("Expected a unicast IPv4 address")
    if timeout is None or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Expected a positive finite timeout")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.connect((str(address), 30045))
        sock.send(_REQUEST)
        # One extra byte prevents accepting an oversized reply as ten bytes.
        reply = sock.recv(11)

    if len(reply) not in (6, 10) or reply[:2] != b"\x0d\x00":
        raise ValueError("Invalid CCM identification reply")
    product = int.from_bytes(reply[4:6], "big")
    if reply[2:4] != b"\x07\x00" or product != 514:
        raise ValueError("Unsupported CCM identification")
    if len(reply) == 6:
        return CCMIdentity(product, None)
    serial = int.from_bytes(reply[6:], "big")
    if not serial:
        raise ValueError("Invalid CCM serial")
    return CCMIdentity(product, serial)
