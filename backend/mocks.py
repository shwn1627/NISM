"""Stand-ins for checks that are not connected yet. Same result shape as real modules.
Delete a placeholder once the real module is plugged in."""
from common import module_result


def mock_identity(text):
    return module_result(
        "identity", "not_run",
        ["The endorsement check is not connected yet."],
        limitations=["Placeholder: this check has not been built into the app yet."])