"""Deterministic cost and ESG comparison calculator for Everclear vs. conventional dyeing."""

from typing import Dict, Any


def compare_everclear_tco_and_esg(
    fabric_weight_kg: float = 1000.0,
    conventional_dye_cost_per_kg_fabric: float = 1.80,
    everclear_dye_cost_per_kg_fabric: float = 1.15,
    ca02_cost_per_kg_fabric: float = 0.65,
    conventional_salt_kg_per_ton: float = 640.0,
) -> Dict[str, Any]:
    """
    Compare chemical/resource usage and ESG impact for a given cotton batch weight.
    """
    if fabric_weight_kg <= 0:
        raise ValueError("fabric_weight_kg must be greater than 0.")

    tons = fabric_weight_kg / 1000.0
    conv_total = round(tons * 1000.0 * conventional_dye_cost_per_kg_fabric, 2)
    everclear_total = round(
        tons * 1000.0 * (everclear_dye_cost_per_kg_fabric + ca02_cost_per_kg_fabric), 2
    )
    salt_avoided_kg = round(tons * conventional_salt_kg_per_ton, 2)

    return {
        "fabric_weight_kg": fabric_weight_kg,
        "conventional_direct_dye_cost": conv_total,
        "everclear_dye_plus_ca02_cost": everclear_total,
        "net_direct_diff": round(everclear_total - conv_total, 2),
        "salt_avoided_kg": salt_avoided_kg,
        "esg_benchmarks": {
            "dye_reduction_pct": 40,
            "water_reduction_pct": 40,
            "time_reduction_pct": 35,
            "electricity_reduction_pct": 35,
            "steam_reduction_pct": 85,
            "co2_reduction_pct": 72,
            "cod_reduction_pct": 80,
            "color_reduction_pct": 95,
        },
        "note": "Internal commercial parameters are illustrative defaults; confirm current mill pricing before quoting.",
    }
