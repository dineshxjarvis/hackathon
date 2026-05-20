"""
Internationalization (i18n) module for AgriFlow.
Provides structured multi-lingual string support for English and Tamil.
"""

STRINGS = {
    "en": {
        "welcome_otp": (
            "🌾 *Welcome - AgriFlow*\n\n"
            "Welcome to AgriFlow! 🌾\n\n"
            "Would you like to apply for agricultural credit?\n\n"
            "🔐 Sending OTP to verify your number...\n"
            "*OTP: 7890* (Demo)\n\n"
            "Reply with OTP to continue"
        ),
        "welcome_new": (
            "🌾 *AgriFlow Onboarding Registry*\n\n"
            "Welcome to AgriFlow! I notice your mobile number is not yet registered in our agricultural credit network.\n\n"
            "Let's register your profile directly here in WhatsApp so you can get an instant credit assessment!\n\n"
            "👤 *Step 1: Please reply with your Full Name:*"
        ),
        "help_menu": (
            "*📋 AgriFlow Help Menu*\n\n"
            "1️⃣ - Apply for Loan\n"
            "2️⃣ - Check Loan Status\n"
            "3️⃣ - View Mandi Prices\n"
            "4️⃣ - Contact Support\n\n"
            "Reply with number or:\n"
            "• \"Hi\" - Start fresh\n"
            "• \"Help\" - This menu"
        ),
        "name_recorded": (
            "👤 *Name Recorded:* {name}\n\n"
            "📍 *Step 2: What is your District Location?*\n"
            "(e.g., Madurai, Chennai, Coimbatore, Salem)"
        ),
        "district_recorded": (
            "📍 *Location Recorded:* {district}\n\n"
            "🌾 *Step 3: What is your primary Crop Commodity?*\n"
            "Please type one of the following:\n"
            "• Rice (நெல்)\n"
            "• Sugarcane (கரும்பு)\n"
            "• Maize (சோளம்)\n"
            "• Groundnut (நிலக்கடலை)\n"
            "• Cotton (பருத்தி)\n"
            "• Banana (வாழைப்பழம்)\n"
            "• Coconut (தேங்காய்)"
        ),
        "crop_recorded": (
            "🌾 *Crop Recorded:* {crop}\n\n"
            "📐 *Step 4: What is your Land Area Size in Acres?*\n"
            "(e.g. 2.50, 4.25, 5.0)"
        ),
        "land_recorded": (
            "📐 *Land Size Recorded:* {land_acres} Acres\n\n"
            "🧪 *Step 5: What is your Soil pH level?*\n"
            "(e.g., 6.5, 7.2)"
        ),
        "ph_recorded": (
            "🧪 *Soil pH Recorded:* {soil_ph}\n\n"
            "🌱 *Step 6: What is the Nitrogen (N) content in your soil (in mg/kg)?*\n"
            "(e.g., 80, 120)"
        ),
        "n_recorded": (
            "🌱 *Nitrogen Recorded:* {nitrogen} mg/kg\n\n"
            "🌱 *Step 7: What is the Phosphorus (P) content in your soil (in mg/kg)?*\n"
            "(e.g., 40, 60)"
        ),
        "p_recorded": (
            "🌱 *Phosphorus Recorded:* {phosphorus} mg/kg\n\n"
            "🌱 *Step 8: What is the Potassium (K) content in your soil (in mg/kg)?*\n"
            "(e.g., 40, 50)"
        ),
        "k_recorded": (
            "🌱 *Potassium Recorded:* {potassium} mg/kg\n\n"
            "☁️ *Step 9: What is the ambient Humidity percentage?*\n"
            "(e.g., 75, 80)"
        ),
        "humidity_recorded": (
            "☁️ *Humidity Recorded:* {humidity}%\n\n"
            "🌧️ *Step 10: What is the Average Annual Rainfall (in mm)?*\n"
            "(e.g., 1000, 1200)"
        ),
        "rainfall_recorded": (
            "🌧️ *Rainfall Recorded:* {rainfall} mm\n\n"
            "🛰️ *Step 11: What is the Satellite NDVI index?*\n"
            "(e.g., 0.75, 0.85)"
        ),
        "registration_failure": (
            "❌ *Registration Failure*\n\n"
            "Something went wrong saving your details to our database. Please type \"Hi\" to restart the registration process."
        ),
        "onboarding_success": (
            "🎉 *Onboarding Completed Successfully!*\n\n"
            "Welcome to AgriFlow, *{name}*! Your digital profile is now securely registered.\n\n"
            "📊 *Assessment Card:*\n"
            "• Name: *{name}*\n"
            "• Mobile: *{mobile}*\n"
            "• Crop: *{crop}*\n"
            "• Location: *{district}*\n"
            "• Land size: *{land_acres:.2f} Acres*\n\n"
            "🎯 Digital Credit Score (DCS): *{dcs_percent:.1f}%*\n"
            "Status: {status}{shap_reasons}\n\n"
            "💰 *Available Credit Limit: ₹{credit_limit:,}*\n\n"
            "Would you like to apply for an instant payout?\n"
            "1️⃣ = ஆம் (Yes - ₹{payout_amount:.0f})\n"
            "2️⃣ = இல்லை (No)"
        ),
        "otp_verified": (
            "✅ *OTP Verified!*\n\n"
            "I need your permission to fetch your farm details from government databases (PM-KISAN, Soil Health Cards).\n\n"
            "Do you give permission?\n"
            "1️⃣ = ஆம் (Yes)\n"
            "2️⃣ = இல்லை (No)"
        ),
        "invalid_otp": (
            "❌ *Invalid OTP*\n\n"
            "Please reply with the 4-digit OTP code (Demo OTP is *7890*) to verify your number, or type \"Hi\" to restart."
        ),
        "permission_granted": (
            "✅ *Permission Granted!*\n\n"
            "*Name:* {name}\n"
            "*Land:* {land_acres:.1f} acres\n"
            "*District:* {district}\n\n"
            "📊 *Credit Assessment*\n"
            "🎯 DCS Score: *{dcs_percent:.1f}%*\n"
            "Status: {status}{shap_reasons}\n\n"
            "💰 *Available Credit Limit: ₹{credit_limit:,}*\n\n"
            "Would you like to apply for a loan?\n"
            "1️⃣ = ஆம் (Yes - ₹{payout_amount:.0f})\n"
            "2️⃣ = இல்லை (No)"
        ),
        "support_thanks": (
            "👋 *Thank you!*\n\n"
            "Feel free to reach out anytime you need agricultural credit.\n\n"
            "📞 Support: +91-XXXX-XXXXX"
        ),
        "valid_option_prompt": (
            "🤔 *Please reply with a valid option:*\n"
            "1️⃣ = ஆம் (Yes)\n"
            "2️⃣ = இல்லை (No)"
        ),
        "loan_approved": (
            "✅ *Loan Approved & Disbursed!*\n\n"
            "💸 Amount: ₹{loan_amount:,}\n"
            "📍 Status: Active (Processing Payout)\n\n"
            "Your credit will be transferred to your linked bank account/UPI within 24 hours.\n\n"
            "🔑 *Loan Details:*\n"
            "• EMI: ₹{emi_amount}/month (12 months)\n"
            "• Interest: 8% p.a. (APR)\n"
            "• Repayment: Auto-debit from mandi sales\n\n"
            "*TXN ID: TXN{last_4}001*\n\n"
            "📋 *Key Fact Statement (KFS) Generated:*\n"
            "Saved as `{kfs_filename}`\n\n"
            "⏰ *Statutory Cooling-Off Period:*\n"
            "You have a 24-hour cooling-off period to cancel this loan penalty-free until:\n"
            "*{cooling_off_expires} UTC*\n\n"
            "Thank you for using AgriFlow! 🌾"
        ),
        "loan_declined": (
            "👋 *Thank you!*\n\n"
            "Your available credit limit of ₹{credit_limit:,} remains active. Type \"Hi\" anytime to restart."
        ),
        "loan_already_disbursed": (
            "🌾 *AgriFlow*\n\n"
            "Your agricultural credit payout has already been processed and is active!\n"
            "Reply \"Hi\" to view prices, or type \"Help\" for options."
        ),
        "fallback_error": (
            "🤔 *Sorry, I didn't understand that.*\n\n"
            "Please reply with \"Hi\" to begin or restart the onboarding process, or type \"Help\" for the menu."
        )
    },
    "ta": {
        "welcome_otp": (
            "🌾 *வரவேற்பு - AgriFlow*\n\n"
            "AgriFlow-க்கு வரவேற்கிறோம்! 🌾\n\n"
            "விவசாய கடனுக்கு விண்ணப்பிக்க விரும்புகிறீர்களா?\n\n"
            "🔐 உங்கள் எண்ணை சரிபார்க்க OTP அனுப்பப்படுகிறது...\n"
            "*OTP: 7890* (டெமோ)\n\n"
            "தொடர OTP உடன் பதிலளிக்கவும்"
        ),
        "welcome_new": (
            "🌾 *AgriFlow ஆன்போர்டிங் பதிவு*\n\n"
            "AgriFlow-க்கு வரவேற்கிறோம்! உங்கள் மொபைல் எண் இன்னும் எங்கள் விவசாய கடன் அமைப்பில் பதிவு செய்யப்படவில்லை.\n\n"
            "உடனடி கடன் மதிப்பீட்டைப் பெற உங்கள் சுயவிவரத்தை நேரடியாக வாட்ஸ்அப்பில் பதிவு செய்யலாம்!\n\n"
            "👤 *படி 1: தயவுசெய்து உங்கள் முழு பெயரை பதிலளிக்கவும்:*"
        ),
        "help_menu": (
            "*📋 AgriFlow உதவி மெனு*\n\n"
            "1️⃣ - கடனுக்கு விண்ணப்பிக்கவும்\n"
            "2️⃣ - கடன் நிலையை சரிபார்க்கவும்\n"
            "3️⃣ - மண்டி விலைகளை பார்க்கவும்\n"
            "4️⃣ - ஆதரவை தொடர்பு கொள்ளவும்\n\n"
            "எண்ணுடன் பதிலளிக்கவும் அல்லது:\n"
            "• \"Hi\" - புதிதாக தொடங்க\n"
            "• \"Help\" - இந்த மெனு"
        ),
        "name_recorded": (
            "👤 *பெயர் பதிவு செய்யப்பட்டது:* {name}\n\n"
            "📍 *படி 2: உங்கள் மாவட்டம் என்ன?*\n"
            "(எ.கா., மதுரை, சென்னை, கோயம்புத்தூர், சேலம்)"
        ),
        "district_recorded": (
            "📍 *இடம் பதிவு செய்யப்பட்டது:* {district}\n\n"
            "🌾 *படி 3: உங்கள் முதன்மை பயிர் என்ன?*\n"
            "தயவுசெய்து பின்வருவனவற்றில் ஒன்றை தட்டச்சு செய்க:\n"
            "• Rice (நெல்)\n"
            "• Sugarcane (கரும்பு)\n"
            "• Maize (சோளம்)\n"
            "• Groundnut (நிலக்கடலை)\n"
            "• Cotton (பருத்தி)\n"
            "• Banana (வாழைப்பழம்)\n"
            "• Coconut (தேங்காய்)"
        ),
        "crop_recorded": (
            "🌾 *பயிர் பதிவு செய்யப்பட்டது:* {crop}\n\n"
            "📐 *படி 4: உங்கள் நிலத்தின் அளவு ஏக்கரில் எவ்வளவு?*\n"
            "(எ.கா. 2.50, 4.25, 5.0)"
        ),
        "land_recorded": (
            "📐 *நிலத்தின் அளவு பதிவு செய்யப்பட்டது:* {land_acres} ஏக்கர்\n\n"
            "🧪 *படி 5: உங்கள் மண்ணின் pH அளவு என்ன?*\n"
            "(எ.கா., 6.5, 7.2)"
        ),
        "ph_recorded": (
            "🧪 *மண்ணின் pH பதிவு செய்யப்பட்டது:* {soil_ph}\n\n"
            "🌱 *படி 6: உங்கள் மண்ணில் உள்ள நைட்ரஜன் (N) அளவு என்ன (mg/kg-இல்)?*\n"
            "(எ.கா., 80, 120)"
        ),
        "n_recorded": (
            "🌱 *நைட்ரஜன் பதிவு செய்யப்பட்டது:* {nitrogen} mg/kg\n\n"
            "🌱 *படி 7: உங்கள் மண்ணில் உள்ள பாஸ்பரஸ் (P) அளவு என்ன (mg/kg-இல்)?*\n"
            "(எ.கா., 40, 60)"
        ),
        "p_recorded": (
            "🌱 *பாஸ்பரஸ் பதிவு செய்யப்பட்டது:* {phosphorus} mg/kg\n\n"
            "🌱 *படி 8: உங்கள் மண்ணில் உள்ள பொட்டாசியம் (K) அளவு என்ன (mg/kg-இல்)?*\n"
            "(எ.கா., 40, 50)"
        ),
        "k_recorded": (
            "🌱 *பொட்டாசியம் பதிவு செய்யப்பட்டது:* {potassium} mg/kg\n\n"
            "☁️ *படி 9: தற்போதைய காற்றின் ஈரப்பதம் (%) எவ்வளவு?*\n"
            "(எ.கா., 75, 80)"
        ),
        "humidity_recorded": (
            "☁️ *ஈரப்பதம் பதிவு செய்யப்பட்டது:* {humidity}%\n\n"
            "🌧️ *படி 10: சராசரி ஆண்டு மழைப்பொழிவு (mm-இல்) எவ்வளவு?*\n"
            "(எ.கா., 1000, 1200)"
        ),
        "rainfall_recorded": (
            "🌧️ *மழைப்பொழிவு பதிவு செய்யப்பட்டது:* {rainfall} mm\n\n"
            "🛰️ *படி 11: செயற்கைக்கோள் NDVI குறியீடு என்ன?*\n"
            "(எ.கா., 0.75, 0.85)"
        ),
        "registration_failure": (
            "❌ *பதிவு தோல்வி*\n\n"
            "உங்கள் விவரங்களை தரவுத்தளத்தில் சேமிப்பதில் சிக்கல் ஏற்பட்டது. மீண்டும் தொடங்க \"Hi\" என்று தட்டச்சு செய்யவும்."
        ),
        "onboarding_success": (
            "🎉 *பதிவு வெற்றிகரமாக முடிந்தது!*\n\n"
            "AgriFlow-க்கு உங்களை வரவேற்கிறோம், *{name}*! உங்கள் சுயவிவரம் பாதுகாப்பாக பதிவு செய்யப்பட்டுள்ளது.\n\n"
            "📊 *மதிப்பீட்டு அட்டை:*\n"
            "• பெயர்: *{name}*\n"
            "• மொபைல்: *{mobile}*\n"
            "• பயிர்: *{crop}*\n"
            "• மாவட்டம்: *{district}*\n"
            "• நில அளவு: *{land_acres:.2f} ஏக்கர்*\n\n"
            "🎯 டிஜிட்டல் கடன் மதிப்பெண் (DCS): *{dcs_percent:.1f}%*\n"
            "நிலை: {status}{shap_reasons}\n\n"
            "💰 *கிடைக்கக்கூடிய கடன் வரம்பு: ₹{credit_limit:,}*\n\n"
            "உடனடி பணப் பட்டுவாடாவுக்கு விண்ணப்பிக்க விரும்புகிறீர்களா?\n"
            "1️⃣ = ஆம் (Yes - ₹{payout_amount:.0f})\n"
            "2️⃣ = இல்லை (No)"
        ),
        "otp_verified": (
            "✅ *OTP சரிபார்க்கப்பட்டது!*\n\n"
            "அரசு தரவுத்தளங்களிலிருந்து (PM-KISAN, மண் சுகாதார அட்டைகள்) உங்கள் பண்ணை விவரங்களைப் பெற உங்கள் அனுமதி தேவை.\n\n"
            "அனுமதி வழங்குகிறீர்களா?\n"
            "1️⃣ = ஆம் (Yes)\n"
            "2️⃣ = இல்லை (No)"
        ),
        "invalid_otp": (
            "❌ *தவறான OTP*\n\n"
            "உங்கள் எண்ணை சரிபார்க்க 4-இலக்க OTP குறியீட்டை (டெமோ OTP *7890*) அனுப்பவும், அல்லது மீண்டும் தொடங்க \"Hi\" என்று தட்டச்சு செய்யவும்."
        ),
        "permission_granted": (
            "✅ *அனுமதி வழங்கப்பட்டது!*\n\n"
            "*பெயர்:* {name}\n"
            "*நிலம்:* {land_acres:.1f} ஏக்கர்\n"
            "*மாவட்டம்:* {district}\n\n"
            "📊 *கடன் மதிப்பீடு*\n"
            "🎯 DCS மதிப்பெண்: *{dcs_percent:.1f}%*\n"
            "நிலை: {status}{shap_reasons}\n\n"
            "💰 *கிடைக்கக்கூடிய கடன் வரம்பு: ₹{credit_limit:,}*\n\n"
            "கடனுக்கு விண்ணப்பிக்க விரும்புகிறீர்களா?\n"
            "1️⃣ = ஆம் (Yes - ₹{payout_amount:.0f})\n"
            "2️⃣ = இல்லை (No)"
        ),
        "support_thanks": (
            "👋 *நன்றி!*\n\n"
            "உங்களுக்கு விவசாய கடன் தேவைப்படும் போதெல்லாம் எங்களை தொடர்பு கொள்ளலாம்.\n\n"
            "📞 உதவி எண்: +91-XXXX-XXXXX"
        ),
        "valid_option_prompt": (
            "🤔 *தயவுசெய்து சரியான விருப்பத்துடன் பதிலளிக்கவும்:*\n"
            "1️⃣ = ஆம் (Yes)\n"
            "2️⃣ = இல்லை (No)"
        ),
        "loan_approved": (
            "✅ *கடன் அங்கீகரிக்கப்பட்டு வழங்கப்பட்டது!*\n\n"
            "💸 தொகை: ₹{loan_amount:,}\n"
            "📍 நிலை: செயலில் உள்ளது (பணம் அனுப்பப்படுகிறது)\n\n"
            "உங்கள் கடன் 24 மணி நேரத்திற்குள் உங்கள் வங்கி கணக்கு/UPI-க்கு மாற்றப்படும்.\n\n"
            "🔑 *கடன் விவரங்கள்:*\n"
            "• EMI: ₹{emi_amount}/திங்கள் (12 மாதங்கள்)\n"
            "• வட்டி: ஆண்டுக்கு 8% (APR)\n"
            "• திருப்பிச் செலுத்துதல்: மண்டி விற்பனையிலிருந்து தானியங்கி கழிவு\n\n"
            "*பரிவர்த்தனை ID: TXN{last_4}001*\n\n"
            "📋 *முக்கிய தகவல் அறிக்கை (KFS) உருவாக்கப்பட்டது:*\n"
            "`{kfs_filename}` என சேமிக்கப்பட்டது\n\n"
            "⏰ *கட்டாய கடன் ரத்து காலம் (Cooling-Off Period):*\n"
            "அபராதம் இன்றி இந்த கடனை ரத்து செய்ய உங்களுக்கு 24 மணிநேர அவகாசம் உள்ளது. கடைசி நேரம்:\n"
            "*{cooling_off_expires} UTC*\n\n"
            "AgriFlow-ஐப் பயன்படுத்தியதற்கு நன்றி! 🌾"
        ),
        "loan_declined": (
            "👋 *நன்றி!*\n\n"
            "உங்களின் ₹{credit_limit:,} கிடைக்கக்கூடிய கடன் வரம்பு செயலில் இருக்கும். மீண்டும் தொடங்க எப்போது வேண்டுமானாலும் \"Hi\" என்று தட்டச்சு செய்யவும்."
        ),
        "loan_already_disbursed": (
            "🌾 *AgriFlow*\n\n"
            "உங்கள் விவசாய கடன் ஏற்கனவே அங்கீகரிக்கப்பட்டு செயலில் உள்ளது!\n"
            "விலைகளைப் பார்க்க \"Hi\" என்று பதிலளிக்கவும், அல்லது மெனுவிற்கு \"Help\" என்று தட்டச்சு செய்யவும்."
        ),
        "fallback_error": (
            "🤔 *மன்னிக்கவும், எனக்கு புரியவில்லை.*\n\n"
            "ஆன்போர்டிங் பதிவைத் தொடங்க \"Hi\" என்று தட்டச்சு செய்யவும் அல்லது மெனுவிற்கு \"Help\" என்று தட்டச்சு செய்யவும்."
        )
    }
}

def t(key: str, lang: str = "en", **kwargs) -> str:
    """
    Retrieve and format a localized string key.
    Falls back to English if the key or language is missing.
    """
    lang_dict = STRINGS.get(lang, STRINGS["en"])
    template = lang_dict.get(key, STRINGS["en"].get(key, ""))
    
    if not template:
        return ""
    try:
        return template.format(**kwargs)
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Error formatting string '{key}' with kwargs {kwargs}: {e}")
        return template
