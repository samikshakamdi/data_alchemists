from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import uvicorn
import base64

from extractor import extract_text_from_pdf, extract_financials
from financial_analyzer import analyze_financials
from research_agent import conduct_research
from scoring import calculate_credit_score
from cam_generator import generate_cam_doc

app = FastAPI(title="Intelli-Credit AI API", description="AI-Powered Corporate Credit Decisioning API")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze")
async def analyze_credit(
    file: UploadFile = File(...),
    company_name: str = Form(...),
    promoter_name: str = Form(...),
    industry_risk: str = Form("Moderate"),
    promoter_risk: str = Form("Low"),
    capacity_utilization: int = Form(80),
    co_notes: str = Form(""),
    fast_mode: bool = Form(False)
):
    try:
        # Step 0: Validate File Type
        if not file.filename.lower().endswith(".pdf"):
             raise ValueError("Only PDF files are supported. Please upload a structured Annual Report.")

        # Step 1: Extract Text & Financials
        pdf_bytes = await file.read()
        
        # If Fast Mode is checked, we limit to 5 pages and disable OCR
        max_p = 5 if fast_mode else 15
        text_data = extract_text_from_pdf(pdf_bytes, max_pages=max_p, use_ocr=not fast_mode)
        financials = extract_financials(text_data)
        
        # Step 2: Financial Analysis
        fin_analysis = analyze_financials(financials)
        
        # Step 3: Research Agent
        research = conduct_research(company_name, promoter_name, text_data, co_notes)
        
        # Step 4: Credit Scoring
        qual_inputs = {
            "Industry Risk": industry_risk,
            "Promoter Risk": promoter_risk,
            "Capacity Utilization": capacity_utilization,
            "Revenue": financials.get("Revenue", 0.0) if financials.get("Revenue") != "Not Found" else 0.0,
            "company_name": company_name,
            "promoter_name": promoter_name,
            "industry": "IT & Services" if industry_risk == "Low" else "Manufacturing",
            "notes": co_notes
        }
        score_data = calculate_credit_score(fin_analysis, research, qual_inputs)
        
        # Step 5: Generate CAM Doc
        cam_doc_io = generate_cam_doc(company_name, financials, fin_analysis, research, score_data, qual_inputs)
        cam_b64 = base64.b64encode(cam_doc_io.getvalue()).decode('utf-8')
        
        return JSONResponse(content={
            "financials": financials,
            "ratios": fin_analysis.get("ratios", {}),
            "red_flags": fin_analysis.get("red_flags", []),
            "strengths": fin_analysis.get("strengths", []),
            "research": {
                "sentiment_score": research.get("sentiment_score"),
                "positive_signals": research.get("positive_signals", []),
                "negative_signals": research.get("negative_signals", []),
                "headlines": research.get("headlines", [])
            },
            "credit_score": score_data,
            "cam_document_b64": cam_b64
        })

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
