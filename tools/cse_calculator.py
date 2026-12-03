"""Deterministic CPB recipe and dosage calculator for Everclear dyeing."""

from typing import Dict, Any


def calculate_everclear_cpb_recipe(
    dye_type: str = "Everclear s/p",
    dye_depth_pct: float = 3.0,
    wet_pickup_pct: float = 80.0,
    naoh_strength_pct: float = 100.0,
    fabric_type: str = "unmercerized_cotton",
    fabric_weight_kg: float = 100.0,
) -> Dict[str, Any]:
    """
    Calculate Evertex CA-02 and NaOH concentrations/weights for CPB cationization.

    Args:
        dye_type: "Everclear", "Everclear s/p", or "Everclear Deep s/p".
        dye_depth_pct: Dye shade depth in % owf (> 0).
        wet_pickup_pct: CPB wet pick-up in % (> 0).
        naoh_strength_pct: Caustic soda (NaOH) commercial strength in % (1-100).
        fabric_type: "unmercerized_cotton" or "mercerized_cotton".
        fabric_weight_kg: Fabric batch weight in kg (> 0).
    """
    if dye_depth_pct <= 0:
        raise ValueError("dye_depth_pct must be greater than 0.")
    if wet_pickup_pct <= 0:
        raise ValueError("wet_pickup_pct must be greater than 0.")
    if not (0 < naoh_strength_pct <= 100):
        raise ValueError("naoh_strength_pct must be between 0 and 100.")
    if fabric_weight_kg <= 0:
        raise ValueError("fabric_weight_kg must be greater than 0.")

    norm_dye = dye_type.strip().lower()
    if "s/p" in norm_dye or "sp" in norm_dye:
        base_g_per_l_100pu = (
            0.1453 * (dye_depth_pct ** 3)
            + 0.1894 * (dye_depth_pct ** 2)
            + 9.3444 * dye_depth_pct
            + 6.815
        ) * 1.25
        recommended_range = "2.0% - 6.0% (Deep s/p: 4.0% - 7.0%)"
        dye_temp_c = 60
    else:
        base_g_per_l_100pu = (
            0.0074 * (dye_depth_pct ** 3)
            + 2.4242 * (dye_depth_pct ** 2)
            + 9.4034 * dye_depth_pct
            + 8.9145
        ) * 1.25
        recommended_range = "0.7% - 4.0%"
        dye_temp_c = 80

    norm_fabric = fabric_type.strip().lower()
    is_mercerized = "merc" in norm_fabric and "unmerc" not in norm_fabric
    fabric_factor = 0.90 if is_mercerized else 1.00

    ca02_g_per_l = round(base_g_per_l_100pu * (100.0 / wet_pickup_pct) * fabric_factor, 2)
    # Standard 4:1 CA-02 to 100% NaOH ratio, adjusted by commercial NaOH strength %
    naoh_100_g_per_l = ca02_g_per_l / 4.0
    naoh_g_per_l = round(naoh_100_g_per_l * (100.0 / naoh_strength_pct), 2)

    pickup_liters = fabric_weight_kg * (wet_pickup_pct / 100.0)
    ca02_kg = round((ca02_g_per_l * pickup_liters) / 1000.0, 3)
    naoh_kg = round((naoh_g_per_l * pickup_liters) / 1000.0, 3)
    dye_kg = round(fabric_weight_kg * (dye_depth_pct / 100.0), 3)

    warnings = []
    if is_mercerized and "regen" in norm_fabric:
        warnings.append("Regenerated cellulosics (Viscose/Tencel/Modal) are not recommended yet.")
    if ca02_g_per_l > 65.0:
        warnings.append("Internal note: CA-02 concentration exceeds 65 g/L; cost advantage vs. conventional may narrow.")

    return {
        "dye_type": dye_type,
        "dye_temp_c": dye_temp_c,
        "recommended_dye_range": recommended_range,
        "dye_depth_pct": dye_depth_pct,
        "wet_pickup_pct": wet_pickup_pct,
        "fabric_type": "mercerized_cotton" if is_mercerized else "unmercerized_cotton",
        "ca02_g_per_l": ca02_g_per_l,
        "naoh_g_per_l": naoh_g_per_l,
        "naoh_strength_pct": naoh_strength_pct,
        "fabric_weight_kg": fabric_weight_kg,
        "estimated_pickup_volume_l": round(pickup_liters, 2),
        "estimated_ca02_kg": ca02_kg,
        "estimated_naoh_kg": naoh_kg,
        "estimated_dye_kg": dye_kg,
        "batching_condition": "25-35°C for 17-20 hrs (20-24 hrs if <20-24°C)",
        "warnings": warnings,
    }
