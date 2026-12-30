"""Synthetic CCM identification datagrams."""

import socket
from unittest.mock import patch

import pytest

from pydanfossair.identification import CCMIdentity, identify_ccm


HOST = "192.0.2.1"
STANDARD = bytes.fromhex("0d 00 07 00 0202")
EXTENDED = STANDARD + bytes.fromhex("81234567")


@pytest.fixture
def udp():
    with patch("pydanfossair.identification.socket.socket") as factory:
        context = factory.return_value
        yield context.__enter__.return_value
        factory.assert_called_once_with(socket.AF_INET, socket.SOCK_DGRAM)
        context.__exit__.assert_called_once()


@pytest.mark.parametrize("reply, serial", [(STANDARD, None), (EXTENDED, 0x81234567)])
def test_identify_ccm(udp, reply, serial):
    udp.recv.return_value = reply
    identity = identify_ccm(HOST, timeout=1.5)
    assert identity == CCMIdentity(514, serial)
    assert str(serial) not in repr(identity)
    udp.settimeout.assert_called_once_with(1.5)
    udp.connect.assert_called_once_with((HOST, 30045))
    udp.send.assert_called_once_with(bytes.fromhex("0c00400011001200130016"))
    udp.recv.assert_called_once_with(11)


@pytest.mark.parametrize("reply", [
    *(EXTENDED[:size] for size in range(10) if size != 6),
    EXTENDED + b"\x01",
    STANDARD + bytes(4),
    bytes.fromhex("0c0007000202"),
    bytes.fromhex("0d0107000202"),
    bytes.fromhex("0d0008000202"),
    bytes.fromhex("0d0007010202"),
    bytes.fromhex("0d0007000203"),
    bytes.fromhex("0d000700020381234567"),
])
def test_invalid_reply(udp, reply):
    udp.recv.return_value = reply
    with pytest.raises(ValueError):
        identify_ccm(HOST)


@pytest.mark.parametrize("operation", ["connect", "send", "recv"])
def test_timeout(udp, operation):
    getattr(udp, operation).side_effect = socket.timeout
    with pytest.raises(socket.timeout):
        identify_ccm(HOST)
    udp.settimeout.assert_called_once_with(2.0)
    getattr(udp, operation).assert_called_once()


@pytest.mark.parametrize("timeout", [None, 0, -1, float("inf"), float("nan")])
def test_invalid_timeout(timeout):
    with pytest.raises(ValueError):
        identify_ccm(HOST, timeout=timeout)


@pytest.mark.parametrize("host", ["localhost", "0.0.0.0", "224.0.0.1", "255.255.255.255"])
def test_invalid_address(host):
    with pytest.raises(ValueError):
        identify_ccm(host)
