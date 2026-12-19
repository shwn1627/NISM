"""Stand-ins for Member 1's modules. Same result shape as the real ones.
Delete a mock once the real module is plugged in."""
from common import module_result


def mock_media(enabled):
    if not enabled:
        return module_result("media", "not_run", ["No image or video was submitted."])
    return module_result(
        "media", "potentially_manipulated",
        ["MOCK: visual inconsistencies detected in 5 of 12 sampled frames."],
        risk=85, confidence=0.89, mock=True,
        limitations=["Mock data. Real model output replaces this."])


def mock_identity(text):
    if not (text or "").strip():
        return module_result("identity", "not_run", ["No text provided."])
    return module_result(
        "identity", "unverified",
        ["MOCK: endorsement not independently verified."],
        risk=60, mock=True,
        limitations=["Mock data. Real endorsement check replaces this."])