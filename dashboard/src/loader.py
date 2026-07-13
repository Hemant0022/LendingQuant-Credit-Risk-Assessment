"""
loader.py — loads all model artifacts once and caches them.
Every Streamlit page imports from here instead of
loading files individually, avoiding redundant disk reads.
"""

import joblib
import json
import numpy as np
import pandas as pd
import streamlit as st
import os

MODELS_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Models')
DATA_PATH   = os.path.join(os.path.dirname(__file__), '..', '..', 'Master_Data')


@st.cache_resource(show_spinner="Loading model artifacts...")
def load_model():
    return joblib.load(os.path.join(MODELS_PATH, 'lgbm_best_model.joblib'))


@st.cache_resource(show_spinner="Loading scaler...")
def load_scaler():
    return joblib.load(os.path.join(MODELS_PATH, 'scaler.joblib'))


@st.cache_resource(show_spinner="Loading feature names...")
def load_feature_names():
    return joblib.load(os.path.join(MODELS_PATH, 'feature_names.joblib'))


@st.cache_resource(show_spinner="Loading SHAP explainer...")
def load_explainer():
    return joblib.load(os.path.join(MODELS_PATH, 'shap_explainer.joblib'))


@st.cache_resource(show_spinner="Loading model metadata...")
def load_metadata():
    with open(os.path.join(MODELS_PATH, 'model_metadata.json'), 'r') as f:
        return json.load(f)


@st.cache_data(show_spinner="Loading SHAP importance...")
def load_shap_importance():
    return pd.read_csv(os.path.join(MODELS_PATH, 'shap_importance.csv'))


@st.cache_data(show_spinner="Loading master dataset...")
def load_master_data():
    return pd.read_csv(os.path.join(DATA_PATH, 'master_dataset_final.csv'))


def get_decision(probability: float, threshold: float) -> dict:
    """
    Business decision engine.
    Returns decision label, color, and icon
    based on the predicted default probability.
    """
    if probability < 0.30:
        return {
            'label'      : 'APPROVE',
            'color'      : '#4CAF50',
            'bg_color'   : '#E8F5E9',
            'icon'       : '✅',
            'description': 'Low default risk. Eligible for loan approval.'
        }
    elif probability < threshold:
        return {
            'label'      : 'MANUAL REVIEW',
            'color'      : '#FF9800',
            'bg_color'   : '#FFF3E0',
            'icon'       : '⚠️',
            'description': 'Moderate risk. Requires human underwriter review.'
        }
    else:
        return {
            'label'      : 'REJECT',
            'color'      : '#F44336',
            'bg_color'   : '#FFEBEE',
            'icon'       : '❌',
            'description': 'High default risk. Loan application declined.'
        }


def get_risk_score(probability: float) -> float:
    """Convert default probability to 0-100 risk score.
    100 = safest, 0 = highest risk."""
    return round((1 - probability) * 100, 1)


def get_top3_reasons(shap_vals_row, feature_names, feature_values, n=3):
    """
    Returns top N features by absolute SHAP value with correct direction label.
    Fixed version: sorts by |SHAP| not signed SHAP, so works for both
    high-risk (positive SHAP) and low-risk (negative SHAP) applicants.
    """
    indices = np.argsort(np.abs(shap_vals_row))[::-1][:n]
    reasons = []
    for i in indices:
        shap_v    = shap_vals_row[i]
        direction = 'increases' if shap_v > 0 else 'reduces'
        impact    = (
            'HIGH'     if abs(shap_v) > 0.1  else
            'MODERATE' if abs(shap_v) > 0.05 else
            'LOW'
        )
        reasons.append({
            'feature'   : feature_names[i],
            'value'     : round(float(feature_values[i]), 4),
            'shap'      : round(float(shap_v), 4),
            'direction' : direction,
            'impact'    : impact,
            'icon'      : '🔴' if shap_v > 0 else '🟢',
            'text'      : (
                f"{feature_names[i]} = {feature_values[i]:.2f} "
                f"[{impact} impact, {direction} default risk]"
            )
        })
    return reasons
