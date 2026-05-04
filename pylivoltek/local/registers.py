# coding: utf-8
from __future__ import absolute_import

from pylivoltek.local.types import LiveValue, RegisterDefinition


LIVE_REGISTER_DEFINITIONS = (
    RegisterDefinition(450, "ac_output_voltage", "AC output voltage", "int16", 0.1, "V"),
    RegisterDefinition(451, "ac_output_current", "AC output current", "int16", 0.1, "A"),
    RegisterDefinition(452, "ac_output_power", "AC output power", "int16", 1, "W"),
    RegisterDefinition(453, "ac_output_frequency", "AC output frequency", "int16", 0.01, "Hz"),
    RegisterDefinition(455, "pv1_input_voltage", "PV1 input voltage", "int16", 0.1, "V"),
    RegisterDefinition(456, "pv2_input_voltage", "PV2 input voltage", "int16", 0.1, "V"),
    RegisterDefinition(457, "pv1_input_current", "PV1 input current", "int16", 0.1, "A"),
    RegisterDefinition(458, "pv2_input_current", "PV2 input current", "int16", 0.1, "A"),
    RegisterDefinition(463, "pv1_input_power", "PV1 input power", "int16", 1, "W"),
    RegisterDefinition(464, "pv2_input_power", "PV2 input power", "int16", 1, "W"),
    RegisterDefinition(466, "pv_input_power", "PV input power", "int32", 1, "W"),
    RegisterDefinition(468, "battery_storage_soc", "Battery storage SOC", "int16", 1, "%"),
    RegisterDefinition(469, "battery_storage_voltage", "Battery storage voltage", "int16", 0.1, "V"),
    RegisterDefinition(470, "battery_storage_current", "Battery storage current", "int16", 0.1, "A"),
    RegisterDefinition(471, "battery_storage_power", "Battery storage power", "int16", 1, "W"),
    RegisterDefinition(474, "load_consumption_voltage", "Load consumption voltage", "int16", 0.1, "V"),
    RegisterDefinition(475, "load_consumption_current", "Load consumption current", "int16", 0.1, "A"),
    RegisterDefinition(476, "load_consumption_power", "Load consumption power", "int16", 1, "W"),
    RegisterDefinition(477, "eps_output_power", "EPS output power", "int16", 1, "W"),
    RegisterDefinition(478, "eps_output_voltage", "EPS output voltage", "int16", 0.1, "V"),
    RegisterDefinition(479, "eps_output_current", "EPS output current", "int16", 0.1, "A"),
    RegisterDefinition(481, "eps_output_frequency", "EPS output frequency", "int16", 0.01, "Hz"),
    RegisterDefinition(543, "utility_grid_import_voltage", "Utility grid import voltage", "int16", 0.1, "V"),
    RegisterDefinition(544, "utility_grid_import_current", "Utility grid import current", "int16", 0.01, "A"),
    RegisterDefinition(545, "utility_grid_import_power", "Utility grid import power", "int16", 1, "W"),
    RegisterDefinition(549, "utility_grid_import_frequency", "Utility grid import frequency", "int16", 0.01, "Hz"),
)


def _signed(raw, bits):
    sign_bit = 1 << (bits - 1)
    return (raw ^ sign_bit) - sign_bit


def _decode_definition(definition, registers):
    if definition.value_type == "uint16":
        if definition.address not in registers:
            return None
        raw = registers[definition.address]
        value = raw * definition.scale
    elif definition.value_type == "int16":
        if definition.address not in registers:
            return None
        raw = registers[definition.address]
        value = _signed(raw, 16) * definition.scale
    elif definition.value_type == "uint32":
        if definition.address not in registers or definition.address + 1 not in registers:
            return None
        raw = (registers[definition.address] << 16) | registers[definition.address + 1]
        value = raw * definition.scale
    elif definition.value_type == "int32":
        if definition.address not in registers or definition.address + 1 not in registers:
            return None
        raw = (registers[definition.address] << 16) | registers[definition.address + 1]
        value = _signed(raw, 32) * definition.scale
    else:
        return None
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return LiveValue(definition.address, definition.name, value, definition.unit, raw)


def decode_live_values(registers):
    values = {}
    for definition in LIVE_REGISTER_DEFINITIONS:
        decoded = _decode_definition(definition, registers)
        if decoded is not None:
            values[definition.key] = decoded
    return values
