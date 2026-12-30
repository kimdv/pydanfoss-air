# pydanfossair

Python module and client for Danfoss Air HRV systems.

## Usage

### Identify one CCM over UDP

```python
from pydanfossair.identification import identify_ccm

identity = identify_ccm("192.0.2.1", timeout=2.0)  # Replace with the CCM IPv4 address
if identity.ccm_serial is not None:
    # The serial identifies the CCM, independently of its IP address.
    serial = identity.ccm_serial
```

This optional read sends one request to UDP port 30045 for division, brand,
product and serial. Supply a unicast IPv4 address. The socket timeout defaults
to two seconds and must be positive and finite. There are no retries.
TCP commands work independently when UDP is blocked.

Only division 7, brand 0 and product 514 have been verified on hardware.
Both reply formats expose `ccm_product_code`. A standard six-byte reply
has `ccm_serial=None` and cannot uniquely identify a device. An extended
ten-byte reply provides the unsigned big-endian CCM serial.

Invalid lengths, malformed headers, unsupported products and zero serials
raise `ValueError`. Network errors propagate as `OSError`, including
`socket.timeout`. The socket closes on success and failure.

### Read all commands

    python -m pydanfossair --host IP_ADDRESS

### Read device information

    python -m pydanfossair --host IP_ADDRESS --device-info

This read-only option prints both serial numbers. Remove them before
sharing the output. You cannot combine `--device-info` with `--command`.

To read the same information from Python:

```python
from pydanfossair.danfossclient import DanfossClient

info = DanfossClient("IP_ADDRESS").read_device_info()
print(info.ccm_product_code, info.ccm_firmware_revision)
print(info.unit_type_code, info.unit_firmware_revision)
```

This optional call reads eight registers over one TCP connection. Run it
separately from `read_all()` and avoid other TCP clients during the read.

| Device | Serial | Code | Hardware | Firmware |
| --- | --- | --- | --- | --- |
| CCM | `ccm_serial` | `ccm_product_code` | `ccm_hardware_revision` | `ccm_firmware_revision` |
| Ventilation unit | `unit_serial` | `unit_type_code` | `unit_hardware_revision` | `unit_firmware_revision` |

Serials and codes are unsigned integers. Use the CCM serial to identify
the controller. Treat zero as unavailable and keep serials out of logs.
Revisions are decimal strings such as `"02.07"`. Type code 2 can refer to
either W2 or A2, so the API does not infer a model name.

### Send update command

    python -m pydanfossair --host IP_ADDRESS --command COMMAND

## Supported commands

- boost_on
- boost_off
- bypass_on
- bypass_off
- automatic_bypass_on
- automatic_bypass_off
- operation_mode_demand
- operation_mode_program
- operation_mode_manual
- set_fan_step_1
- set_fan_step_2
- set_fan_step_3
- set_fan_step_4
- set_fan_step_5
- set_fan_step_6
- set_fan_step_7
- set_fan_step_8
- set_fan_step_9
- set_fan_step_10
