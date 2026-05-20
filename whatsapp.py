import logging
import os
from typing import Dict, Tuple
from agri_stack import get_farmer_data, add_loan, add_farmer, get_farmer_by_mobile_exact
from services.state_manager import create_state_manager
from services.credit_engine import CreditScorer
from utils.compliance import generate_kfs_pdf
from utils.i18n import t
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

def get_msg(key: str, session: dict, **kwargs) -> str:
    """Retrieve localized message based on session language."""
    lang = session.get("lang", "en")
    return t(key, lang, **kwargs)

import logging
import os
from typing import Dict, Tuple
from agri_stack import get_farmer_data, add_loan, add_farmer, get_farmer_by_mobile_exact
from services.state_manager import create_state_manager
from services.credit_engine import CreditScorer
from utils.compliance import generate_kfs_pdf
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Twilio Credentials (from .env)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_SID", "VA144bfb0e3ccf0e8f8103b255f889b6b7")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_TOKEN", "43032008541d176d6e84872956fbfca1")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_PHONE", "whatsapp:+14155238886")

# Bot conversation states mapping
STATES = {
    "WELCOME": 0,
    "REG_NAME": 1,
    "REG_DISTRICT": 2,
    "REG_CROP": 3,
    "REG_LAND": 4,
    "OTP_SENT": 5,
    "OTP_VERIFIED": 6,
    "LOAN_OFFERED": 7,
    "LOAN_DISBURSED": 8
}

# Sample OTP (demo)
DEMO_OTP = "7890"

# Lazy-loaded global services
_state_manager = None
credit_scorer = CreditScorer()

async def get_state_manager():
    """Get or initialize the state manager"""
    global _state_manager
    if _state_manager is None:
        _state_manager = await create_state_manager()
    return _state_manager

async def handle_message(message_body: str, from_phone: str) -> Tuple[str, str]:
    """
    Process incoming WhatsApp message and generate stateful response asynchronously.
    """
    mgr = await get_state_manager()
    user_session = await mgr.get_session(from_phone)
    
    response, new_state = await _handle_message_core(message_body, from_phone, user_session)
    
    await mgr.set_session(from_phone, user_session)
    return response, new_state

async def _handle_message_core(message_body: str, from_phone: str, user_session: dict) -> Tuple[str, str]:
    """
    Core state machine handler.
    """
    message_upper = message_body.strip().upper()
    logger.info(f"Processing WhatsApp message from {from_phone}: {message_body}")
    
    # Detect language (Tamil characters) and set session language
    if any('\u0B80' <= ch <= '\u0BFF' for ch in message_body):
        user_session["lang"] = "ta"
    else:
        user_session["lang"] = "en"
    
    current_state = user_session.get("state", "WELCOME")

    # --- RESET / HI COMMANDS ---
    if message_upper in ['HI', 'HELLO', 'வணக்கம்', 'RESET', 'START']:
        farmer = get_farmer_by_mobile_exact(from_phone)
        
        if farmer:
            user_session["state"] = "OTP_SENT"
            user_session["data"] = {"farmer": farmer}
            response = get_msg("welcome_otp", user_session)
            return response, "OTP_SENT"
        else:
            user_session["state"] = "REG_NAME"
            user_session["data"] = {}
            response = get_msg("welcome_new", user_session)
            return response, "REG_NAME"

    # --- HELP MENU REQUESTS ---
    if message_upper in ['HELP', 'MENU']:
        response = """*📋 AgriFlow Help Menu*

1️⃣ - Apply for Loan
2️⃣ - Check Loan Status  
3️⃣ - View Mandi Prices
4️⃣ - Contact Support

Reply with number or:
• "Hi" - Start fresh
• "Help" - This menu"""
        return response, "HELP"

    # --- 1. CONVERSATIONAL REGISTRATION FLOW ---
    if current_state == "REG_NAME":
        name = message_body.strip()
        user_session["data"]["name"] = name
        user_session["state"] = "REG_DISTRICT"
        
        response = get_msg("name_recorded", user_session, name=name)
        return response, "REG_DISTRICT"

    elif current_state == "REG_DISTRICT":
        district = message_body.strip()
        user_session["data"]["district"] = district
        user_session["state"] = "REG_CROP"
        
        response = get_msg("district_recorded", user_session, district=district)
        return response, "REG_CROP"

    elif current_state == "REG_CROP":
        crop_input = message_body.strip().lower()
        
        # Simple fuzzy crop mapping matching localized Tamil crop names
        crop = "Rice"
        if "sugarcane" in crop_input or "கரும்பு" in crop_input:
            crop = "Sugarcane"
        elif "maize" in crop_input or "சோளம்" in crop_input:
            crop = "Maize"
        elif "groundnut" in crop_input or "நிலக்கடலை" in crop_input:
            crop = "Groundnut"
        elif "cotton" in crop_input or "பருத்தி" in crop_input:
            crop = "Cotton"
        elif "banana" in crop_input or "வாழை" in crop_input:
            crop = "Banana"
        elif "coconut" in crop_input or "தேங்காய்" in crop_input:
            crop = "Coconut"
        else:
            crop = message_body.strip().capitalize()
            
        user_session["data"]["crop"] = crop
        user_session["state"] = "REG_LAND"
        
        response = get_msg("crop_recorded", user_session, crop=crop)
        return response, "REG_LAND"

    elif current_state == "REG_LAND":
        try:
            land_acres = float(message_body.strip())
        except ValueError:
            land_acres = 2.50
            
        user_session["data"]["land_acres"] = land_acres
        user_session["state"] = "REG_SOIL_PH"
        
        response = get_msg("land_recorded", user_session, land_acres=land_acres)
        return response, "REG_SOIL_PH"

    elif current_state == "REG_SOIL_PH":
        try:
            soil_ph = float(message_body.strip())
        except ValueError:
            soil_ph = 6.5
            
        user_session["data"]["soil_ph"] = soil_ph
        user_session["state"] = "REG_NITROGEN"
        
        response = get_msg("ph_recorded", user_session, soil_ph=soil_ph)
        return response, "REG_NITROGEN"

    elif current_state == "REG_NITROGEN":
        try:
            nitrogen = float(message_body.strip())
        except ValueError:
            nitrogen = 80.0
            
        user_session["data"]["nitrogen"] = nitrogen
        user_session["state"] = "REG_PHOSPHORUS"
        
        response = get_msg("n_recorded", user_session, nitrogen=nitrogen)
        return response, "REG_PHOSPHORUS"

    elif current_state == "REG_PHOSPHORUS":
        try:
            phosphorus = float(message_body.strip())
        except ValueError:
            phosphorus = 40.0
            
        user_session["data"]["phosphorus"] = phosphorus
        user_session["state"] = "REG_POTASSIUM"
        
        response = get_msg("p_recorded", user_session, phosphorus=phosphorus)
        return response, "REG_POTASSIUM"

    elif current_state == "REG_POTASSIUM":
        try:
            potassium = float(message_body.strip())
        except ValueError:
            potassium = 40.0
            
        user_session["data"]["potassium"] = potassium
        user_session["state"] = "REG_HUMIDITY"
        
        response = get_msg("k_recorded", user_session, potassium=potassium)
        return response, "REG_HUMIDITY"

    elif current_state == "REG_HUMIDITY":
        try:
            humidity = float(message_body.strip())
        except ValueError:
            humidity = 80.0
            
        user_session["data"]["humidity"] = humidity
        user_session["state"] = "REG_RAINFALL"
        
        response = get_msg("humidity_recorded", user_session, humidity=humidity)
        return response, "REG_RAINFALL"

    elif current_state == "REG_RAINFALL":
        try:
            rainfall = float(message_body.strip())
        except ValueError:
            rainfall = 1000.0
            
        user_session["data"]["rainfall"] = rainfall
        user_session["state"] = "REG_NDVI"
        
        response = get_msg("rainfall_recorded", user_session, rainfall=rainfall)
        return response, "REG_NDVI"

    elif current_state == "REG_NDVI":
        try:
            ndvi = float(message_body.strip())
        except ValueError:
            ndvi = 0.75
            
        user_session["data"]["ndvi"] = ndvi
        
        name = user_session["data"]["name"]
        district = user_session["data"]["district"]
        crop = user_session["data"]["crop"]
        land_acres = user_session["data"]["land_acres"]
        soil_ph = user_session["data"]["soil_ph"]
        nitrogen = user_session["data"]["nitrogen"]
        phosphorus = user_session["data"]["phosphorus"]
        potassium = user_session["data"]["potassium"]
        humidity = user_session["data"]["humidity"]
        rainfall = user_session["data"]["rainfall"]
        
        # Build complete model payload
        farmer_data = {
            "name": name,
            "mobile": from_phone,
            "district": district,
            "crop": crop,
            "land_acres": land_acres,
            "soil_ph": soil_ph,
            "ndvi": ndvi,
            "dcs_score": 0.0,
            "nitrogen": nitrogen,
            "phosphorus": phosphorus,
            "potassium": potassium,
            "humidity": humidity,
            "rainfall": rainfall
        }
        
        success = add_farmer(farmer_data)
        
        if success:
            # Calculate DCS using ML Scorer
            dcs_result = credit_scorer.score(farmer_data)
            
            user_session["state"] = "LOAN_OFFERED"
            user_session["data"] = {
                "farmer": farmer_data,
                "dcs_result": dcs_result
            }
            
            # Format SHAP explainability if DCS is low
            shap_reasons = ""
            if dcs_result["dcs_percent"] < 70.0:
                reasons = [item["reason"] for item in dcs_result.get("shap_explanations", [])]
                if reasons:
                    shap_reasons = "\n\n⚠️ *Risk Factors Identified (ML Explainability):*\n• " + "\n• ".join(reasons)
            
            response = f"""🎉 *Onboarding Completed Successfully!*

Welcome to AgriFlow, *{name}*! Your digital profile is now securely registered.

📊 *Assessment Card:*
• Name: *{name}*
• Mobile: *{from_phone}*
• Crop: *{crop}*
• Location: *{district}*
• Land size: *{land_acres:.2f} Acres*

🎯 Digital Credit Score (DCS): *{dcs_result['dcs_percent']:.1f}%*
Status: {dcs_result['status']}{shap_reasons}

💰 *Available Credit Limit: ₹{dcs_result['limit']:,}*

Would you like to apply for an instant payout?
1️⃣ = ஆம் (Yes - ₹{dcs_result['limit']*0.3:.0f})
2️⃣ = இல்லை (No)"""
        else:
            user_session["state"] = "WELCOME"
            response = get_msg("registration_failure", user_session)
            
        return response, user_session["state"]

    # --- 2. STANDARD ONBOARDING & LOAN FLOW ---
    elif current_state == "OTP_SENT":
        if message_upper == DEMO_OTP:
            user_session["state"] = "OTP_VERIFIED"
            response = get_msg("otp_verified", user_session)
            return response, "OTP_VERIFIED"
        else:
            response = get_msg("invalid_otp", user_session)
            return response, "OTP_SENT"

    elif current_state == "OTP_VERIFIED":
        if message_upper == '1':  # Yes
            farmer = user_session["data"]["farmer"]
            dcs_result = credit_scorer.score(farmer)
            
            user_session["state"] = "LOAN_OFFERED"
            user_session["data"]["dcs_result"] = dcs_result
            
            # Format SHAP explainability if DCS is low
            shap_reasons = ""
            if dcs_result["dcs_percent"] < 70.0:
                reasons = [item["reason"] for item in dcs_result.get("shap_explanations", [])]
                if reasons:
                    shap_reasons = "\n\n⚠️ *Risk Factors Identified (ML Explainability):*\n• " + "\n• ".join(reasons)
            
            response = f"""✅ *Permission Granted!*

*Name:* {farmer.get('name')}
*Land:* {farmer.get('land_acres', 0):.1f} acres
*District:* {farmer.get('district')}

📊 *Credit Assessment*
🎯 DCS Score: *{dcs_result['dcs_percent']:.1f}%*
Status: {dcs_result['status']}{shap_reasons}

💰 *Available Credit Limit: ₹{dcs_result['limit']:,}*

Would you like to apply for a loan?
1️⃣ = ஆம் (Yes - ₹{dcs_result['limit']*0.3:.0f})
2️⃣ = இல்லை (No)"""
            return response, "LOAN_OFFERED"
        elif message_upper == '2':  # No
            user_session["state"] = "WELCOME"
            response = """👋 *Thank you!*

Feel free to reach out anytime you need agricultural credit.

📞 Support: +91-XXXX-XXXXX"""
            return response, "WELCOME"
        else:
            response = """🤔 *Please reply with a valid option:*
1️⃣ = ஆம் (Yes)
2️⃣ = இல்லை (No)"""
            return response, "OTP_VERIFIED"

    elif current_state == "LOAN_OFFERED":
        if message_upper == '1':  # Apply
            farmer = user_session["data"]["farmer"]
            dcs_result = user_session["data"]["dcs_result"]
            loan_amount = int(dcs_result['limit'] * 0.3)
            
            # Generate KFS compliance PDF
            kfs_loan_data = {
                "name": farmer.get("name"),
                "mobile": from_phone,
                "amount": loan_amount,
                "loan_id": f"TXN_{from_phone[-4:]}001"
            }
            kfs_path = generate_kfs_pdf(kfs_loan_data)
            
            # Calculate Cooling-Off Period (24 Hours)
            cooling_off_expires_at = datetime.utcnow() + timedelta(hours=24)
            
            # Extract SHAP explanations
            shap_explanations = dcs_result.get("shap_explanations", [])
            
            # Record loan in SQLite database with compliance fields
            add_loan(
                mobile=from_phone,
                amount=loan_amount,
                purpose="AGRICULTURAL_CREDIT",
                cooling_off_expires_at=cooling_off_expires_at,
                shap_explanations=shap_explanations,
                kfs_pdf_path=kfs_path
            )
            
            response = f"""✅ *Loan Approved & Disbursed!*

💸 Amount: ₹{loan_amount:,}
📍 Status: Active (Processing Payout)

Your credit will be transferred to your linked bank account/UPI within 24 hours.

🔑 *Loan Details:*
• EMI: ₹{loan_amount//12}/month (12 months)
• Interest: 8% p.a. (APR)
• Repayment: Auto-debit from mandi sales

*TXN ID: TXN{from_phone[-4:]}001*

📋 *Key Fact Statement (KFS) Generated:*
Saved as `{os.path.basename(kfs_path)}`

⏰ *Statutory Cooling-Off Period:*
You have a 24-hour cooling-off period to cancel this loan penalty-free until:
*{cooling_off_expires_at.strftime('%Y-%m-%d %H:%M:%S')} UTC*

Thank you for using AgriFlow! 🌾"""
            
            user_session["state"] = "LOAN_DISBURSED"
            return response, "LOAN_DISBURSED"
        elif message_upper == '2':  # No
            user_session["state"] = "WELCOME"
            response = f"""👋 *Thank you!*

Your available credit limit of ₹{user_session["data"]["dcs_result"]["limit"]:,} remains active. Type "Hi" anytime to restart."""
            return response, "WELCOME"
        else:
            response = """🤔 *Please reply with a valid option:*
1️⃣ = Apply (Yes)
2️⃣ = Decline (No)"""
            return response, "LOAN_OFFERED"

    # --- 3. LOAN DISBURSED DEFAULT ---
    elif current_state == "LOAN_DISBURSED":
        response = """🌾 *AgriFlow*

Your agricultural credit payout has already been processed and is active!
Reply "Hi" to view prices, or type "Help" for options."""
        return response, "HELP"

    # --- 4. FALLBACK ---
    else:
        response = """🤔 *Sorry, I didn't understand that.*

Please reply with "Hi" to begin or restart the onboarding process, or type "Help" for the menu."""
        return response, "HELP"

def format_whatsapp_response(message: str) -> str:
    """
    Format response as Twilio TwiML XML
    """
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{message}</Message>
</Response>"""
    return twiml
