"""
Credit Risk Engine for AgriFlow.
Computes Digital Credit Score (DCS) using a scikit-learn RandomForestClassifier.
Generates simulated SHAP feature attribution/explanations for risk factors.
"""
import logging
import random
import numpy as np
from typing import Dict, Any, List, Tuple
from sklearn.ensemble import RandomForestClassifier
from ndvi import get_ndvi, get_crop_health_status

logger = logging.getLogger(__name__)

# Standard ideal crop parameters (from Kaggle crop recommendations) for SHAP analysis
IDEAL_PARAMS = {
    "Rice": {"N": 80.0, "P": 40.0, "K": 40.0, "soil_ph": 6.5, "rainfall": 1000.0, "humidity": 80.0, "ndvi": 0.85, "land_acres": 5.0},
    "Maize": {"N": 80.0, "P": 45.0, "K": 20.0, "soil_ph": 6.2, "rainfall": 600.0, "humidity": 65.0, "ndvi": 0.80, "land_acres": 5.0},
    "Cotton": {"N": 120.0, "P": 60.0, "K": 20.0, "soil_ph": 6.0, "rainfall": 700.0, "humidity": 70.0, "ndvi": 0.82, "land_acres": 5.0},
    "Coconut": {"N": 30.0, "P": 15.0, "K": 50.0, "soil_ph": 6.0, "rainfall": 1500.0, "humidity": 80.0, "ndvi": 0.85, "land_acres": 5.0},
    "Coffee": {"N": 100.0, "P": 30.0, "K": 30.0, "soil_ph": 6.0, "rainfall": 1800.0, "humidity": 80.0, "ndvi": 0.85, "land_acres": 5.0},
    "Groundnut": {"N": 40.0, "P": 30.0, "K": 30.0, "soil_ph": 6.5, "rainfall": 500.0, "humidity": 70.0, "ndvi": 0.78, "land_acres": 5.0},
    "Sugarcane": {"N": 90.0, "P": 40.0, "K": 30.0, "soil_ph": 6.5, "rainfall": 1200.0, "humidity": 75.0, "ndvi": 0.80, "land_acres": 5.0},
    "Banana": {"N": 100.0, "P": 75.0, "K": 50.0, "soil_ph": 6.5, "rainfall": 1000.0, "humidity": 80.0, "ndvi": 0.80, "land_acres": 5.0},
}

DEFAULT_IDEALS = {"N": 80.0, "P": 40.0, "K": 40.0, "soil_ph": 6.5, "rainfall": 1000.0, "humidity": 80.0, "ndvi": 0.80, "land_acres": 5.0}

def check_weather_anomaly(rainfall: float, crop: str) -> Tuple[bool, str, float, float]:
    """
    Checks if rainfall deviates significantly from a baseline average (from IDEAL_PARAMS).
    Returns (anomaly_detected, anomaly_type, multiplier, baseline_average).
    """
    ideals = IDEAL_PARAMS.get(crop, DEFAULT_IDEALS)
    baseline = ideals.get("rainfall", 1000.0)
    
    # Trigger if deviation is > 35%
    lower_bound = baseline * 0.65
    upper_bound = baseline * 1.35
    
    if rainfall < lower_bound:
        # Drought anomaly: scale credit down by 25% (multiplier 0.75)
        return True, "DROUGHT_ANOMALY", 0.75, baseline
    elif rainfall > upper_bound:
        # Flood anomaly: scale credit down by 20% (multiplier 0.80)
        return True, "FLOOD_ANOMALY", 0.80, baseline
        
    return False, "NORMAL", 1.0, baseline

class CreditScorer:
    """Production-grade agricultural credit assessment engine"""
    
    def __init__(self):
        # Initialize and train a mock RandomForest to support predict_proba pipeline
        self._clf = RandomForestClassifier(n_estimators=10, random_state=42)
        self._initialize_model()

    def _initialize_model(self):
        """Fit a basic model with synthetic data to satisfy the scikit-learn API requirements"""
        # Features: [N, P, K, pH, rainfall, humidity, NDVI, land_acres]
        X = []
        y = []
        
        # Add high-scoring samples (Class 1 = Approved)
        for _ in range(50):
            X.append([
                random.uniform(70, 110),  # N
                random.uniform(35, 55),   # P
                random.uniform(35, 55),   # K
                random.uniform(6.0, 7.0), # pH
                random.uniform(800, 1500),# rainfall
                random.uniform(70, 90),   # humidity
                random.uniform(0.75, 0.95),# NDVI
                random.uniform(4.0, 8.0)  # land
            ])
            y.append(1)
            
        # Add low-scoring samples (Class 0 = Rejected)
        for _ in range(50):
            X.append([
                random.uniform(10, 40),   # N
                random.uniform(10, 25),   # P
                random.uniform(10, 25),   # K
                random.uniform(4.0, 5.0), # pH
                random.uniform(100, 400), # rainfall
                random.uniform(30, 50),   # humidity
                random.uniform(0.3, 0.5), # NDVI
                random.uniform(0.5, 2.0)  # land
            ])
            y.append(0)
            
        self._clf.fit(np.array(X), np.array(y))
        logger.info("CreditScorer ML model initialized and trained successfully.")

    def score(self, farmer_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate credit score using ML classifier, compute SHAP attributions,
        and recommend credit limits.
        
        Args:
            farmer_data: Dictionary containing farmer details.
            
        Returns:
            Dict containing scores, limits, and compliance/risk explainability.
        """
        try:
            # Extract features
            name = farmer_data.get("name", "Farmer")
            mobile = farmer_data.get("mobile", "")
            crop = farmer_data.get("crop", "Rice")
            district = farmer_data.get("district", "Unknown")
            
            land_acres = float(farmer_data.get("land_acres", 2.5))
            soil_ph = float(farmer_data.get("soil_ph", 6.5))
            nitrogen = float(farmer_data.get("nitrogen", 80.0))
            phosphorus = float(farmer_data.get("phosphorus", 40.0))
            potassium = float(farmer_data.get("potassium", 40.0))
            humidity = float(farmer_data.get("humidity", 80.0))
            rainfall = float(farmer_data.get("rainfall", 1000.0))
            
            # Fetch NDVI from module
            ndvi = get_ndvi(district)
            
            # Prepare feature vector for RandomForest predict
            features = np.array([[
                nitrogen, phosphorus, potassium, soil_ph, rainfall, humidity, ndvi, land_acres
            ]])
            
            # Predict probability of approval (class 1)
            prob_approve = float(self._clf.predict_proba(features)[0][1])
            
            # Blend with rule-based metrics to maintain parity with legacy logic
            land_score = min(land_acres / 5.0, 1.0)
            weather_score = min(rainfall / 1500.0, 1.0)
            if rainfall < 300.0:
                weather_score *= 0.5
                
            total_nutrients = nitrogen + phosphorus + potassium
            soil_score = min(total_nutrients / 220.0, 1.0)
            ph_factor = max(0.6, min(1.0 - abs(soil_ph - 6.5) * 0.1, 1.0))
            soil_score = round(soil_score * ph_factor, 2)
            
            group_risk = 0.9
            
            legacy_dcs = (
                0.25 * land_score +
                0.25 * ndvi +
                0.20 * weather_score +
                0.15 * soil_score +
                0.15 * group_risk
            )
            
            # Ensemble score (60% ML prediction, 40% legacy formula)
            dcs = round(0.6 * prob_approve + 0.4 * legacy_dcs, 3)
            
            # Convert to percentage
            dcs_percent = round(dcs * 100, 1)
            
            # Credit limit computation
            base_limit = 15000
            variable_limit = int(dcs * 50000)
            credit_limit = base_limit + variable_limit
            
            # Weather anomaly adjustment
            anomaly_detected, anomaly_type, weather_multiplier, baseline_rain = check_weather_anomaly(rainfall, crop)
            if anomaly_detected:
                credit_limit = int(credit_limit * weather_multiplier)
            
            # Status mapping
            if dcs >= 0.7:
                status = "APPROVED"
            elif dcs >= 0.5:
                status = "UNDER_REVIEW"
            else:
                status = "REJECTED"
                
            # Perform simulated SHAP explainability
            shap_explanations = self._explain_risk(farmer_data, crop, ndvi)
            
            logger.info(f"DCS for {name} ({mobile}): {dcs_percent}% (Status: {status}, Weather Anomaly: {anomaly_type})")
            
            # Write DcsAuditTrail dynamically to the database
            try:
                from database import SessionLocal
                from models import DcsAuditTrail
                
                db_session = SessionLocal()
                audit_entry = DcsAuditTrail(
                    farmer_mobile=mobile,
                    dcs_score=dcs_percent,
                    ndvi_score=round(ndvi, 2),
                    land_score=round(land_score, 2),
                    soil_score=soil_score,
                    weather_score=round(weather_score, 2),
                    nitrogen=nitrogen,
                    phosphorus=phosphorus,
                    potassium=potassium,
                    soil_ph=soil_ph,
                    rainfall=rainfall,
                    ndvi_value=round(ndvi, 2),
                    weather_anomaly_detected=anomaly_detected,
                    weather_anomaly_reason=anomaly_type if anomaly_detected else "NORMAL"
                )
                db_session.add(audit_entry)
                db_session.commit()
                db_session.close()
                logger.info(f"DcsAuditTrail recorded successfully for mobile: {mobile}")
            except Exception as audit_err:
                logger.error(f"Failed to record DcsAuditTrail: {audit_err}")
            
            return {
                "dcs": dcs,
                "dcs_percent": dcs_percent,
                "limit": credit_limit,
                "status": status,
                "shap_explanations": shap_explanations,
                "weather_anomaly_detected": anomaly_detected,
                "weather_anomaly_reason": anomaly_type,
                "weather_multiplier": weather_multiplier,
                "details": {
                    "land_score": round(land_score, 2),
                    "ndvi": round(ndvi, 2),
                    "ndvi_status": get_crop_health_status(ndvi),
                    "weather_risk": round(weather_score, 2),
                    "group_risk": group_risk,
                    "soil_ph": round(soil_ph, 2),
                    "soil_score": soil_score,
                    "crop": crop,
                    "nutrients": {"N": nitrogen, "P": phosphorus, "K": potassium}
                }
            }
            
        except Exception as e:
            logger.error(f"Error in CreditScorer.score: {e}")
            return {
                "dcs": 0.5,
                "dcs_percent": 50.0,
                "limit": 25000,
                "status": "ERROR",
                "shap_explanations": [],
                "error": str(e)
            }

    def _explain_risk(self, data: Dict[str, Any], crop: str, ndvi: float) -> List[Dict[str, Any]]:
        """
        Mock SHAP feature attribution:
        Computes feature deviations from ideal crop-specific thresholds,
        and returns negative attribution contributions with user-friendly messages.
        """
        ideals = IDEAL_PARAMS.get(crop, DEFAULT_IDEALS)
        explanations = []
        
        # 1. Land Acres
        land = float(data.get("land_acres", 2.5))
        if land < ideals["land_acres"]:
            dev = (ideals["land_acres"] - land) / ideals["land_acres"]
            explanations.append({
                "feature": "land_acres",
                "importance": dev * -0.3,
                "reason": f"Smaller farm size of {land:.2f} Acres (vs recommended {ideals['land_acres']:.1f}+ Acres)"
            })
            
        # 2. Nitrogen
        n = float(data.get("nitrogen", 80.0))
        if n < ideals["N"]:
            dev = (ideals["N"] - n) / ideals["N"]
            explanations.append({
                "feature": "nitrogen",
                "importance": dev * -0.25,
                "reason": f"Suboptimal soil Nitrogen of {n:.1f} mg/kg (ideal for {crop} is {ideals['N']:.1f}+ mg/kg)"
            })
            
        # 3. Phosphorus
        p = float(data.get("phosphorus", 40.0))
        if p < ideals["P"]:
            dev = (ideals["P"] - p) / ideals["P"]
            explanations.append({
                "feature": "phosphorus",
                "importance": dev * -0.2,
                "reason": f"Low soil Phosphorus of {p:.1f} mg/kg (ideal for {crop} is {ideals['P']:.1f}+ mg/kg)"
            })
            
        # 4. Potassium
        k = float(data.get("potassium", 40.0))
        if k < ideals["K"]:
            dev = (ideals["K"] - k) / ideals["K"]
            explanations.append({
                "feature": "potassium",
                "importance": dev * -0.2,
                "reason": f"Suboptimal Potassium level of {k:.1f} mg/kg (ideal for {crop} is {ideals['K']:.1f}+ mg/kg)"
            })
            
        # 5. Soil pH
        ph = float(data.get("soil_ph", 6.5))
        ph_diff = abs(ph - ideals["soil_ph"])
        if ph_diff > 0.5:
            explanations.append({
                "feature": "soil_ph",
                "importance": ph_diff * -0.2,
                "reason": f"Extreme soil pH level of {ph:.2f} (optimal target for {crop} is {ideals['soil_ph']:.1f})"
            })
            
        # 6. Rainfall
        rain = float(data.get("rainfall", 1000.0))
        if rain < ideals["rainfall"]:
            dev = (ideals["rainfall"] - rain) / ideals["rainfall"]
            explanations.append({
                "feature": "rainfall",
                "importance": dev * -0.15,
                "reason": f"Low average rainfall of {rain:.1f} mm (vs ideal crop water supply of {ideals['rainfall']:.1f} mm)"
            })
            
        # 7. NDVI
        if ndvi < ideals["ndvi"]:
            dev = (ideals["ndvi"] - ndvi) / ideals["ndvi"]
            explanations.append({
                "feature": "ndvi",
                "importance": dev * -0.3,
                "reason": f"Unsatisfactory vegetation NDVI score of {ndvi:.2f} (indicating potential crop stress/disease)"
            })

        # Sort negative attributions by severity (highest negative importance)
        explanations.sort(key=lambda x: x["importance"])
        
        # Return top 2 negative risk factors
        return explanations[:2]
