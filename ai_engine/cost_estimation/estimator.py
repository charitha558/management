"""
Deterministic Construction Cost Estimation Engine.
Computes exact costs strictly from user-supplied quantities, rates, and labour inputs.
No fabricated AI predictions are used.
"""

from typing import Dict, Any

# Standard allowance percentages for "Other Expenses" (MEP, fixtures, permits, contingency)
OVERHEAD_BY_TYPE: Dict[str, float] = {
    "Residential": 12.0,
    "Commercial": 15.0,
    "Industrial": 10.0,
    "Institutional": 16.0,
    "Infrastructure": 18.0,
}


def format_inr(amount: float) -> str:
    """Format a numeric value using Indian Rupee numbering conventions."""
    value = round(float(amount))
    negative = value < 0
    s = str(abs(value))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.insert(0, rest)
        formatted = ",".join(parts) + "," + last3
    return f"{'-' if negative else ''}₹{formatted}"


def estimate_construction_cost(
    building_area_sqft: float,
    floors: int,
    construction_type: str,
    cement_qty: float,
    cement_rate: float,
    steel_qty: float,
    steel_rate: float,
    sand_qty: float,
    sand_rate: float,
    labour_cost: float,
    other_expenses_override: float | None = None,
    other_expenses_pct: float | None = None,
) -> Dict[str, Any]:
    """
    Calculate deterministic construction cost breakdown in INR.
    Formula:
      cement_cost = cement_qty * cement_rate
      steel_cost  = steel_qty * steel_rate
      sand_cost   = sand_qty * sand_rate
      subtotal    = cement_cost + steel_cost + sand_cost + labour_cost
      other_exp   = explicit override if provided, else subtotal * (overhead_pct / 100)
      total       = subtotal + other_exp
    """
    cement_cost = round(float(cement_qty) * float(cement_rate), 2)
    steel_cost = round(float(steel_qty) * float(steel_rate), 2)
    sand_cost = round(float(sand_qty) * float(sand_rate), 2)
    labour_total = round(float(labour_cost), 2)

    material_total = round(cement_cost + steel_cost + sand_cost, 2)
    subtotal = round(material_total + labour_total, 2)

    applied_pct = (
        float(other_expenses_pct)
        if other_expenses_pct is not None
        else OVERHEAD_BY_TYPE.get(construction_type, 12.0)
    )

    if other_expenses_override is not None and other_expenses_override >= 0:
        other_expenses = round(float(other_expenses_override), 2)
        applied_pct = round((other_expenses / subtotal) * 100, 2) if subtotal > 0 else 0.0
    else:
        other_expenses = round(subtotal * (applied_pct / 100.0), 2)

    total_estimated_cost = round(subtotal + other_expenses, 2)
    total_built_area = max(float(building_area_sqft) * max(int(floors), 1), 1.0)
    cost_per_sqft_footprint = round(total_estimated_cost / max(float(building_area_sqft), 1.0), 2)
    cost_per_sqft_builtup = round(total_estimated_cost / total_built_area, 2)

    distribution = [
        {"name": "Cement", "value": cement_cost, "pct": round((cement_cost / total_estimated_cost * 100), 1) if total_estimated_cost else 0},
        {"name": "Steel", "value": steel_cost, "pct": round((steel_cost / total_estimated_cost * 100), 1) if total_estimated_cost else 0},
        {"name": "Sand", "value": sand_cost, "pct": round((sand_cost / total_estimated_cost * 100), 1) if total_estimated_cost else 0},
        {"name": "Labour", "value": labour_total, "pct": round((labour_total / total_estimated_cost * 100), 1) if total_estimated_cost else 0},
        {"name": "Other Expenses", "value": other_expenses, "pct": round((other_expenses / total_estimated_cost * 100), 1) if total_estimated_cost else 0},
    ]

    return {
        "building_area_sqft": float(building_area_sqft),
        "floors": int(floors),
        "total_builtup_sqft": round(total_built_area, 2),
        "construction_type": construction_type,
        "cement_cost": cement_cost,
        "steel_cost": steel_cost,
        "sand_cost": sand_cost,
        "material_total": material_total,
        "labour_cost": labour_total,
        "other_expenses": other_expenses,
        "other_expenses_pct": applied_pct,
        "total_estimated_cost": total_estimated_cost,
        "total_formatted": format_inr(total_estimated_cost),
        "cost_per_sqft_footprint": cost_per_sqft_footprint,
        "cost_per_sqft_builtup": cost_per_sqft_builtup,
        "distribution": distribution,
        "calculation_note": (
            "Calculated deterministically from your entered quantities, unit rates, and labour cost. "
            f"Other expenses ({applied_pct:.1f}%) cover permits, MEP, fixtures, and contingency."
        ),
    }
