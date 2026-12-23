"""
Construction Project Delay Risk Prediction Module.

Transparency Note:
Because no historical validated construction delay dataset is attached to this
academic demo, this module combines:
1. A transparent, deterministic rule-based risk scoring formula (primary explanation).
2. A Scikit-learn feature-scaling reference score derived from documented heuristic weights.

Every output is explicitly marked as a DEMO PREDICTION and NOT a validated ML model.
"""

from typing import Dict, Any, List
import numpy as np

try:
    from sklearn.preprocessing import MinMaxScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

LABOUR_SCORE = {"High": 0.0, "Adequate": 0.0, "Medium": 12.0, "Low": 26.0, "Critical": 34.0}
MATERIAL_SCORE = {"High": 0.0, "Adequate": 0.0, "Medium": 12.0, "Low": 26.0, "Critical": 34.0}
WEATHER_SCORE = {
    "Clear": 0.0,
    "Normal": 2.0,
    "Cloudy": 4.0,
    "Extreme Heat": 10.0,
    "Light Rain": 9.0,
    "Heavy Rain": 18.0,
    "Monsoon": 22.0,
    "Storm": 26.0,
}
COMPLEXITY_SCORE = {"Low": 2.0, "Medium": 8.0, "High": 16.0, "Very High": 22.0}


def predict_delay_risk(
    planned_duration_days: int,
    current_progress_pct: float,
    labour_availability: str,
    material_availability: str,
    weather_condition: str,
    project_complexity: str,
    elapsed_days: int | None = None,
) -> Dict[str, Any]:
    """Evaluate construction delay risk using transparent demo scoring rules."""
    duration = max(int(planned_duration_days), 1)
    progress = max(0.0, min(float(current_progress_pct), 100.0))

    # Derive schedule gap if elapsed days provided
    schedule_risk = 0.0
    factors: List[str] = []
    recommendations: List[str] = []

    if elapsed_days is not None and elapsed_days >= 0:
        expected_progress = min((float(elapsed_days) / duration) * 100.0, 100.0)
        lag = expected_progress - progress
        if lag > 25:
            schedule_risk = 30.0
            factors.append(
                f"Severe schedule lag: Actual progress ({progress:.1f}%) trails elapsed timeline ({expected_progress:.1f}%) by {lag:.1f}%."
            )
            recommendations.append("Perform a critical-path recovery plan and add parallel work crews on lagging activities.")
        elif lag > 10:
            schedule_risk = 18.0
            factors.append(
                f"Moderate schedule lag: Actual progress ({progress:.1f}%) is {lag:.1f}% behind expected ({expected_progress:.1f}%)."
            )
            recommendations.append("Review milestone dependencies weekly and re-sequence non-blocking tasks.")
        elif lag > 0:
            schedule_risk = 7.0
            factors.append(
                f"Minor schedule lag: Actual progress ({progress:.1f}%) is slightly below expected ({expected_progress:.1f}%)."
            )
        else:
            factors.append(
                f"On or ahead of schedule: Actual progress ({progress:.1f}%) meets/exceeds expected ({expected_progress:.1f}%)."
            )
    else:
        # Without elapsed days, consider long remaining work on large duration
        if progress < 30 and duration <= 120:
            schedule_risk = 16.0
            factors.append(f"Compressed timeline: Only {progress:.1f}% completed within a short {duration}-day plan.")
            recommendations.append("Lock procurement milestones early and tighten weekly sprint targets.")

    lab_pts = LABOUR_SCORE.get(labour_availability, 12.0)
    mat_pts = MATERIAL_SCORE.get(material_availability, 12.0)
    wea_pts = WEATHER_SCORE.get(weather_condition, 5.0)
    cmp_pts = COMPLEXITY_SCORE.get(project_complexity, 8.0)

    if lab_pts >= 24:
        factors.append(f"Labour constraint ({labour_availability}): Staffing shortages slow daily output.")
        recommendations.append("Onboard backup subcontractors or arrange staggered overtime shifts for skilled trades.")
    elif lab_pts >= 10:
        factors.append(f"Moderate labour availability ({labour_availability}): Monitor crew attendance closely.")

    if mat_pts >= 24:
        factors.append(f"Material bottleneck ({material_availability}): Risk of idle labour waiting on deliveries.")
        recommendations.append("Activate secondary pre-approved suppliers and maintain a 10–14 day buffer stock for cement/steel.")
    elif mat_pts >= 10:
        factors.append(f"Moderate material availability ({material_availability}): Track reorder levels proactively.")

    if wea_pts >= 16:
        factors.append(f"Adverse weather ({weather_condition}): Outdoor concreting, excavation, and crane work are affected.")
        recommendations.append("Schedule weather-sensitive work earlier and shift crews to covered interior/finishing activities during rain.")
    elif wea_pts >= 9:
        factors.append(f"Weather caution ({weather_condition}): Minor site interruptions possible.")

    if cmp_pts >= 16:
        factors.append(f"High project complexity ({project_complexity}): Multi-trade coordination increases rework risk.")
        recommendations.append("Hold daily 15-minute coordination huddles between structural, MEP, and safety leads.")

    raw_components = np.array([[schedule_risk, lab_pts, mat_pts, wea_pts, cmp_pts]], dtype=float)
    total_raw = float(np.sum(raw_components))
    max_possible = 128.0

    # Normalize via Scikit-learn MinMaxScaler when available
    if SKLEARN_AVAILABLE:
        scaler = MinMaxScaler(feature_range=(0, 100))
        scaler.fit(np.array([[0.0], [max_possible]]))
        risk_score = float(np.clip(scaler.transform([[total_raw]])[0][0], 0.0, 100.0))
    else:
        risk_score = float(np.clip((total_raw / max_possible) * 100.0, 0.0, 100.0))

    risk_score = round(risk_score, 1)

    if risk_score >= 60.0:
        risk_level = "High"
        estimated_delay_days = max(14, round(duration * (risk_score / 420.0)))
    elif risk_score >= 33.0:
        risk_level = "Medium"
        estimated_delay_days = max(5, round(duration * (risk_score / 620.0)))
    else:
        risk_level = "Low"
        estimated_delay_days = max(0, round(duration * (risk_score / 1200.0)))

    if not recommendations:
        recommendations = [
            "Maintain current staffing and procurement cadence.",
            "Continue weekly planned-vs-actual progress reviews.",
            "Keep buffer stock on critical materials above reorder thresholds.",
        ]

    model_mode = (
        "Demo Prediction — Transparent Rule-Based Model with Scikit-learn Normalization (Not a validated ML prediction)"
        if SKLEARN_AVAILABLE
        else "Demo Prediction — Transparent Rule-Based Model (Not a validated ML prediction)"
    )

    return {
        "risk_level": risk_level,
        "risk_score": risk_score,
        "estimated_delay_days": int(estimated_delay_days),
        "potential_delay_factors": factors,
        "suggested_corrective_actions": recommendations,
        "score_breakdown": {
            "schedule_gap": round(schedule_risk, 1),
            "labour_impact": round(lab_pts, 1),
            "material_impact": round(mat_pts, 1),
            "weather_impact": round(wea_pts, 1),
            "complexity_impact": round(cmp_pts, 1),
        },
        "model_mode": model_mode,
        "is_demo_prediction": True,
    }
