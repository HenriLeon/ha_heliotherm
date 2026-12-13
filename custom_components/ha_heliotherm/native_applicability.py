"""Advisory applicability from current poll only; never controls subscriptions."""

# Conservative mappings from existing catalogue and observed controller evidence.
# Unmapped codes deliberately remain unknown, even when nonzero.
_RULES = {
    "fresh_water_station": ("sp_006", {0: "not_applicable", 1: "applicable"}),
    "mixing_circuit_1": ("sp_199", {2: "applicable"}),
    "mixing_circuit_2": ("sp_222", {0: "not_applicable"}),
    "cooling": ("sp_264", {0: "not_applicable"}),
    "solar_thermal": ("sp_271", {0: "not_applicable"}),
    "modulating_compressor": ("sp_315", {0: "not_applicable", 1: "applicable"}),
}
_CONFIG_KEYS = {key for key, _ in _RULES.values()}
_FLOW_CATEGORIES = {"primary_flow_sensor", "secondary_flow_sensor"}
_PHASE_ADDRESSES = {("MP", n) for n in range(76, 83)}


def applicability_attributes(parameter, data):
    """Return advisory attributes, without retaining stale configuration evidence."""
    category = parameter.applicability
    result = {"applicability_category": category, "applicability": "unknown"}
    if parameter.key in _CONFIG_KEYS or category == "general":
        result.update(applicability="applicable", applicability_evidence="general_or_configuration_parameter")
    elif category in _RULES:
        key, mapping = _RULES[category]
        code = data.get(key)
        result.update(applicability=mapping.get(code, "unknown"),
                      applicability_evidence=key, applicability_configuration_code=code)
    elif category in _FLOW_CATEGORIES or parameter.address in _PHASE_ADDRESSES:
        value = data.get(parameter.key)
        result.update(applicability=("applicable" if isinstance(value, (int, float)) and value > 0
                                     else "unconfirmed" if value is not None else "unknown"),
                      applicability_evidence="current_measurement")
    else:
        result.update(applicability="unconfirmed" if parameter.key in data else "unknown",
                      applicability_evidence="no_verified_equipment_rule")
    return result
