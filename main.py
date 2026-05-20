"""
AgriFlow FastAPI Server
Main entry point with WhatsApp webhook, mandi webhook, and API endpoints
"""
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AgriFlow API",
    description="Agricultural Credit Platform with WhatsApp Integration",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import modules
from whatsapp import handle_message, format_whatsapp_response
from mandi_webhook import process_mandi_sale, get_mandi_prices
from agri_stack import get_all_farmers, get_all_loans, add_farmer, get_farmer_data, get_farmer_by_mobile_exact, delete_farmer, update_farmer_fields
from services.credit_engine import CreditScorer
from fastapi.responses import HTMLResponse

credit_scorer = CreditScorer()

# --- ENDPOINTS ---

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - Serves AgriFlow Interactive Dashboard UI"""
    try:
        with open("dashboard.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except Exception as e:
        logger.error(f"Error serving dashboard.html: {e}")
        return HTMLResponse(content=f"<h1>AgriFlow Dashboard Error</h1><p>{str(e)}</p>", status_code=500)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AgriFlow"}

# --- WHATSAPP WEBHOOK ---

@app.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    """
    Twilio WhatsApp webhook endpoint
    Receives incoming messages and sends bot responses
    
    Expected form data:
    - From: WhatsApp sender number (whatsapp:+919876543210)
    - Body: Message text
    """
    
    try:
        form_data = await request.form()
        
        # Extract message details
        from_number = form_data.get("From", "").replace("whatsapp:", "")
        message_body = form_data.get("Body", "").strip()
        
        logger.info(f"WhatsApp from {from_number}: {message_body}")
        
        # Process message through bot
        response_text, response_type = await handle_message(message_body, from_number)
        
        # Format as TwiML XML
        twiml = format_whatsapp_response(response_text)
        
        return Response(content=twiml, media_type="application/xml")
    
    except Exception as e:
        logger.error(f"WhatsApp webhook error: {e}")
        error_twiml = format_whatsapp_response(
            "❌ *Error Processing Message*\n\nPlease try again or contact support."
        )
        return Response(content=error_twiml, media_type="application/xml")

# --- MANDI WEBHOOK ---

@app.post("/webhook/mandi")
async def mandi_webhook(request: Request):
    """
    e-NAM Mandi sale webhook endpoint
    Triggered when farmer's crop is sold on e-NAM
    
    Expected JSON:
    {
        "farmer_mobile": "9876543210",
        "commodity": "Rice",
        "quantity": 5.0,
        "sale_amount": 16000,
        "mandi_id": "ENAM-TN-2025-001"
    }
    """
    
    try:
        data = await request.json()
        
        # Validate required fields
        required = ["farmer_mobile", "commodity", "quantity", "sale_amount", "mandi_id"]
        if not all(field in data for field in required):
            return {"error": "Missing required fields", "required": required}
        
        # Process mandi sale
        result = process_mandi_sale(
            farmer_mobile=data["farmer_mobile"],
            commodity=data["commodity"],
            quantity=data["quantity"],
            sale_amount=data["sale_amount"],
            mandi_id=data["mandi_id"]
        )
        
        logger.info(f"Mandi processed: {result['status']}")
        
        return result
    
    except Exception as e:
        logger.error(f"Mandi webhook error: {e}")
        return {"status": "error", "error": str(e)}

# --- MANDI PRICES ---

@app.get("/mandi-prices/{district}")
async def get_mandi_prices_endpoint(district: str):
    """
    Get current mandi prices for a district
    
    Args:
        district: District name (e.g., Madurai, Coimbatore)
    
    Returns:
        Dict with commodity prices
    """
    
    return get_mandi_prices(district)

# --- API ENDPOINTS ---

@app.get("/api/test")
async def test_endpoint():
    """Test endpoint to verify API is working"""
    return {
        "status": "ok",
        "message": "API is responding",
        "timestamp": "2025-01-13"
    }

@app.get("/api/farmers")
async def get_farmers():
    """Get all registered farmers"""
    return get_all_farmers()

@app.post("/api/farmers")
async def create_farmer(request: Request):
    """Add a new farmer to the database"""
    try:
        data = await request.json()
        
        # Validate required fields
        required = ["name", "mobile", "district", "crop", "land_acres"]
        if not all(field in data for field in required):
            return {"status": "error", "message": f"Missing required fields: {', '.join(required)}"}
            
        mobile = str(data["mobile"]).strip()
        if not mobile:
            return {"status": "error", "message": "Mobile number cannot be empty."}
            
        # Check if already exists using exact match to prevent false positives from fuzzy last-4 logic
        existing = get_farmer_by_mobile_exact(mobile)
        if existing:
            return {"status": "error", "message": f"A farmer with mobile number {mobile} already exists."}
            
        # Extract fields with default values for soil chemistry if not provided
        farmer_data = {
            "name": str(data["name"]).strip(),
            "mobile": mobile,
            "district": str(data["district"]).strip(),
            "crop": str(data["crop"]).strip(),
            "land_acres": float(data.get("land_acres", 2.5)),
            "soil_ph": float(data.get("soil_ph", 6.5)),
            "ndvi": float(data.get("ndvi", 0.75)),
            "dcs_score": float(data.get("dcs_score", 0.0)),
            "nitrogen": float(data.get("nitrogen", 80.0)),
            "phosphorus": float(data.get("phosphorus", 40.0)),
            "potassium": float(data.get("potassium", 40.0)),
            "humidity": float(data.get("humidity", 80.0)),
            "rainfall": float(data.get("rainfall", 1000.0))
        }
        
        success = add_farmer(farmer_data)
        if success:
            return {"status": "success", "message": f"Farmer {farmer_data['name']} added successfully!"}
        else:
            return {"status": "error", "message": "Failed to store farmer record in SQLite database."}
            
    except Exception as e:
        logger.error(f"Error creating farmer: {e}")
        return {"status": "error", "message": str(e)}

@app.put("/api/farmers/{mobile}")
async def update_farmer_endpoint(mobile: str, request: Request):
    """Update farmer fields in SQLite"""
    try:
        data = await request.json()
        success = update_farmer_fields(mobile, data)
        if success:
            return {"status": "success", "message": "Farmer updated successfully!"}
        else:
            return {"status": "error", "message": "Failed to update farmer record in SQLite database."}
    except Exception as e:
        logger.error(f"Error updating farmer: {e}")
        return {"status": "error", "message": str(e)}

@app.delete("/api/farmers/{mobile}")
async def delete_farmer_endpoint(mobile: str):
    """Delete a farmer from SQLite database"""
    try:
        success = delete_farmer(mobile)
        if success:
            return {"status": "success", "message": "Farmer deleted successfully!"}
        else:
            return {"status": "error", "message": "Failed to delete farmer from SQLite database."}
    except Exception as e:
        logger.error(f"Error deleting farmer: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/loans")
async def get_loans():
    """Get all recent transactions/loans"""
    return get_all_loans()

@app.post("/api/assess")
async def assess_credit(request: Request):
    """Recalculate credit risk and credit limit dynamically"""
    try:
        data = await request.json()
        result = credit_scorer.score(data)
        return result
    except Exception as e:
        logger.error(f"On-the-fly DCS assessment error: {e}")
        return {"error": str(e)}

# --- ERROR HANDLERS ---

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return {
        "error": "Internal Server Error",
        "message": str(exc)
    }

# --- STARTUP/SHUTDOWN ---

@app.on_event("startup")
async def startup_event():
    """Called when server starts"""
    logger.info("🌾 AgriFlow server starting...")
    try:
        from whatsapp import get_state_manager
        await get_state_manager()
    except Exception as e:
        logger.error(f"Failed to initialize StateManager on startup: {e}")
    logger.info("WhatsApp webhook ready at: /webhook/whatsapp")
    logger.info("Mandi webhook ready at: /webhook/mandi")

@app.on_event("shutdown")
async def shutdown_event():
    """Called when server shuts down"""
    logger.info("🌾 AgriFlow server shutting down...")

# --- RUN SERVER ---

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    logger.info(f"Starting server on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True
    )
