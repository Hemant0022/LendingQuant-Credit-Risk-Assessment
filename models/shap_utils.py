import numpy as np

def get_top3_reasons(shap_vals_row, feature_names, feature_values, n=3):
    """
    Returns the top N most influential features for one prediction.
    Positive SHAP values increase default risk.
    Negative SHAP values reduce default risk.
    """

    indices = np.argsort(np.abs(shap_vals_row))[::-1][:n]

    reasons = []

    for i in indices:

        shap_v = float(shap_vals_row[i])

        direction = (
            "increases default risk"
            if shap_v > 0
            else "reduces default risk"
        )

        abs_val = abs(shap_v)

        if abs_val > 0.30:
            impact = "VERY HIGH"
        elif abs_val > 0.15:
            impact = "HIGH"
        elif abs_val > 0.05:
            impact = "MODERATE"
        else:
            impact = "LOW"

        reasons.append({
            "feature": feature_names[i],
            "value": round(float(feature_values[i]), 4),
            "shap": round(shap_v, 4),
            "direction": direction,
            "impact": impact,
            "text":
                f"{feature_names[i]} = {float(feature_values[i]):.4f} "
                f"({impact} impact, {direction})"
        })

    return reasons
