import io
import os
import tempfile

import cv2
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from main import app

client = TestClient(app)


def _make_ad_image(lines: list[str], size=(900, 520), bg=(255, 255, 255), fg=(15, 23, 42)) -> bytes:
    img = Image.new("RGB", size, bg)
    draw = ImageDraw.Draw(img)
    y = 32
    for line in lines:
        draw.text((36, y), line, fill=fg, font_size=24)
        y += 52
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_multiregion_image() -> bytes:
    img = Image.new("RGB", (1000, 600), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    # Left panel
    draw.rectangle([20, 20, 480, 260], outline=(0, 0, 0), width=2)
    draw.text((40, 50), "Guaranteed 200% returns in 30 days", fill=(0, 0, 0), font_size=22)
    draw.text((40, 100), "Zero risk AI trading bot", fill=(0, 0, 0), font_size=22)
    # Right panel
    draw.rectangle([500, 300, 980, 560], outline=(0, 0, 0), width=2)
    draw.text((520, 340), "Join WhatsApp VIP group today only", fill=(0, 0, 0), font_size=22)
    draw.text((520, 390), "SEBI Reg: INH000000001", fill=(0, 0, 0), font_size=22)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_video_bytes(text: str) -> bytes:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tmp.close()
    try:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(tmp.name, fourcc, 2.0, (800, 300))
        img = Image.new("RGB", (800, 300), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((40, 120), text, fill=(0, 0, 0))
        frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        for _ in range(4):
            writer.write(frame)
        writer.release()
        with open(tmp.name, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(tmp.name):
            os.remove(tmp.name)


def test_full_advertisement_image_pipeline():
    ad_bytes = _make_ad_image(
        [
            "WEALTH ACCELERATOR VIP",
            "Endorsed by Vikram Mehta",
            "Guaranteed 200% returns in 30 days",
            "Rs. 15,000+ daily with zero risk",
            "Limited availability: only 50 spots left",
            "Join our WhatsApp VIP group today only",
            "SEBI Reg: INH000000001",
            "Visit https://sebi-profit-vip.xyz/join",
        ]
    )

    resp = client.post(
        "/analyze/combined",
        files={"file": ("promo_ad.png", ad_bytes, "image/png")},
        data={"text": "", "url": "", "registration_no": "", "mock_media_on": "false"},
    )
    assert resp.status_code == 200
    body = resp.json()

    # 1-2. Media received and screened
    media = body["modules"]["media"]
    assert media["status"] != "not_run"
    assert media["filename"] == "promo_ad.png"

    # 3. OCR extracted visible text
    assert body["ocr"]["status"] == "extracted"
    assert body["text_sources"]["ocr_text_extracted"] is True
    assert body["text_sources"]["user_text_provided"] is False

    # 4-8. Investment claims detected
    inv = body["modules"]["investment"]
    assert inv["status"] == "suspicious"
    rules = {m["rule"] for m in inv["matches"]}
    assert "guaranteed_returns" in rules
    assert "daily_profit" in rules
    assert "risk_free" in rules
    assert "limited_slots" in rules
    assert "tips_group" in rules

    # 9-10. Identity & endorsement checked (unverified, not fake)
    ident = body["modules"]["identity"]
    assert ident["status"] == "unverified"
    assert "Vikram Mehta" in ident["identified_people"]

    # 11. Platform & SEBI registration extracted and validated
    plat = body["modules"]["platform"]
    assert plat["status"] in ("suspicious_indicators", "not_verified")
    assert "INH000000001" in body["extracted_entities"]["registration_numbers"]

    # 12. Overall coverage > 0
    assert body["overall"]["evidence_coverage"] == 1.0
    assert body["overall"]["score"] is not None


def test_image_with_no_text():
    blank = Image.new("RGB", (400, 300), (240, 240, 240))
    buf = io.BytesIO()
    blank.save(buf, format="PNG")

    resp = client.post(
        "/analyze/combined",
        files={"file": ("blank.png", buf.getvalue(), "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ocr"]["status"] == "no_text_detected"
    assert body["modules"]["investment"]["status"] == "not_run"
    assert body["modules"]["media"]["status"] != "not_run"


def test_multiregion_image():
    resp = client.post(
        "/analyze/combined",
        files={"file": ("multi.png", _make_multiregion_image(), "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["ocr"]["status"] == "extracted"
    assert body["modules"]["investment"]["status"] == "suspicious"
    rules = {m["rule"] for m in body["modules"]["investment"]["matches"]}
    assert "ai_trading" in rules
    assert "guaranteed_returns" in rules


def test_video_with_promotional_text():
    vid_bytes = _make_video_bytes("Guaranteed 200% returns zero risk")
    resp = client.post(
        "/analyze/combined",
        files={"file": ("promo.mp4", vid_bytes, "video/mp4")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["modules"]["media"]["media_type"] == "video"
    assert body["modules"]["media"]["frames_sampled"] >= 1
    assert body["ocr"]["status"] == "extracted"
    assert body["modules"]["investment"]["status"] == "suspicious"


def test_image_plus_manual_text():
    ad_bytes = _make_ad_image(["Guaranteed 200% returns"])
    resp = client.post(
        "/analyze/combined",
        files={"file": ("ad.png", ad_bytes, "image/png")},
        data={"text": "Join our Telegram VIP group today only"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["text_sources"]["user_text_provided"] is True
    assert body["text_sources"]["ocr_text_extracted"] is True
    rules = {m["rule"] for m in body["modules"]["investment"]["matches"]}
    assert "guaranteed_returns" in rules
    assert "tips_group" in rules


def test_empty_and_invalid_files():
    empty_resp = client.post(
        "/analyze/combined",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert empty_resp.status_code == 400

    invalid_resp = client.post(
        "/analyze/combined",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert invalid_resp.status_code == 400


def test_apex_global_fintech_post_ocr_improvements():
    ad_bytes = _make_ad_image(
        [
            "Apex Global FinTech",
            "Trading Secret Revealed",
            "No Financial Experience Needed",
            "Trading Signals & Guaranteed Success",
            "Endorsed by Vikram Mehta",
            "Guaranteed 200% returns in 30 days",
            "215,000+ DAILY with zero risk",
            "SEBI Re:",
            "#FAKE12345-TEST",
        ],
        size=(960, 600),
    )

    resp = client.post(
        "/analyze/combined",
        files={"file": ("apex_ad.png", ad_bytes, "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()

    # OCR extracted and tracked confidence
    assert body["ocr"]["status"] == "extracted"
    assert isinstance(body["ocr"]["confidence"], float)
    assert body["ocr"]["normalized_text"]

    # 1-5. Identity: Vikram Mehta is person, Apex Global FinTech is org, marketing phrases excluded
    ident = body["modules"]["identity"]
    assert ident["status"] == "unverified"
    assert "Vikram Mehta" in ident["identified_people"]
    for bad_phrase in (
        "Trading Secret Revealed",
        "Financial Experience Needed",
        "Trading Signals",
        "Guaranteed Success",
        "Apex Global FinTech",
    ):
        assert bad_phrase not in ident["identified_people"]
    assert any("Apex Global FinTech" in org for org in ident["identified_organisations"])
    assert len(ident["claimed_relationships"]) >= 1

    # 6-7. Split-line #FAKE12345-TEST extracted and passed to platform module
    assert "#FAKE12345-TEST" in body["extracted_entities"]["registration_numbers"]
    plat = body["modules"]["platform"]
    assert plat["status"] != "not_run"
    assert any("#FAKE12345-TEST" in ind for ind in plat["indicators"])

    # 8. Investment claims still detected
    rules = {m["rule"] for m in body["modules"]["investment"]["matches"]}
    assert "guaranteed_returns" in rules
    assert "risk_free" in rules
    assert "daily_profit" in rules


def test_identity_refinement_cases():
    from modules.identity import analyze_identity

    # 1. Apex Global FinTech with Chief AI Strategist + duplicate mention + neutral SEBI mention
    res = analyze_identity(
        "Apex Global FinTech\n"
        "Vikram Mehta, Chief AI Strategist\n"
        "Vikram Mehta, Chief AI Strategist at Apex Global FinTech\n"
        "SEBI Reg: #FAKE12345-TEST"
    )
    assert res["status"] == "unverified"
    assert res["identified_people"] == ["Vikram Mehta"]
    assert res["identified_designations"] == ["Chief AI Strategist"]
    assert res["identified_organisations"] == ["Apex Global FinTech"]
    assert "Securities and Exchange Board of India (SEBI)" in res["institutions_mentioned"]
    # Deduplicated: only 1 employment_affiliation relationship, no regulatory_approval
    assert len(res["claimed_relationships"]) == 1
    rel = res["claimed_relationships"][0]
    assert rel["relationship_type"] == "employment_affiliation"
    assert rel["person"] == "Vikram Mehta"
    assert rel["organisation"] == "Apex Global FinTech"
    assert rel["status"] == "unverified"
    assert rel["supporting_source"] is None
    assert rel["date_checked"]

    # 2. Explicit endorsement + regulatory approval claims
    res2 = analyze_identity(
        "Endorsed by Rohan Kulkarni. SEBI approved returns for Apex Global FinTech."
    )
    types = {r["relationship_type"] for r in res2["claimed_relationships"]}
    assert "brand_endorsement" in types
    assert "regulatory_approval" in types

    # 3. Unknown person with no org/designation
    res3 = analyze_identity("Join session with Priya Nair today.")
    assert res3["status"] == "unverified"
    assert res3["identified_people"] == ["Priya Nair"]
    assert res3["claimed_relationships"][0]["status"] == "unverified"


