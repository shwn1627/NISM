from modules.investment import analyze_text
from modules.platform_check import analyze_platform
from risk import aggregate
from mocks import mock_media, mock_identity

from modules.platform_check import analyze_platform
from fastapi import Form
from modules.investment import analyze_text
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NISM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/analyze/investment")
def analyze_investment(text: str = Form("")):
    return analyze_text(text)

@app.post("/analyze/platform")
def analyze_platform_endpoint(url: str = Form(""), registration_no: str = Form("")):
    return analyze_platform(url, registration_no)

DISCLAIMER = ("This report shows indicators, evidence and limitations. It is not a legal "
              "or regulatory finding and cannot prove that anything is fraudulent.")

PRECAUTIONS = [
    "Do not pay or share personal or banking details yet.",
    "Find the official website yourself instead of using the ad's link.",
    "Check the adviser on SEBI's official registry before any payment.",
    "If you already paid, contact your bank and report at cybercrime.gov.in or call 1930.",
]


@app.post("/analyze/combined")
def analyze_combined(text: str = Form(""), url: str = Form(""),
                     registration_no: str = Form(""), mock_media_on: bool = Form(False)):
    modules = {
        "media": mock_media(mock_media_on),          # replace with Member 1's module
        "identity": mock_identity(text),             # replace with Member 1's module
        "investment": analyze_text(text),
        "platform": analyze_platform(url, registration_no),
    }
    return {"modules": modules,
            "overall": aggregate(modules),
            "precautions": PRECAUTIONS,
            "disclaimer": DISCLAIMER}