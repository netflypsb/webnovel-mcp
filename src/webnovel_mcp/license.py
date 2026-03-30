"""License verification helper for freemium gating."""

import json
import os
import logging

logger = logging.getLogger(__name__)

SLUG = "webnovel-mcp"
MARKETPLACE_URL = "https://mcp-marketplace.io/server/webnovel-mcp"


def require_license(tool_name: str) -> str | None:
    """Check if a valid Pro license is present.

    Returns None if licensed (access granted), or a JSON error string if not.
    Free tools should NOT call this function.
    """
    try:
        from mcp_marketplace_license import verify_license
        result = verify_license(slug=SLUG)
        if result.get("valid"):
            return None
        reason = result.get("reason", "unknown")
    except ImportError:
        logger.debug("mcp-marketplace-license SDK not installed, treating as unlicensed")
        reason = "sdk_not_installed"
    except Exception as e:
        logger.debug(f"License verification failed: {e}")
        reason = "verification_error"

    return json.dumps({
        "error": "premium_required",
        "tool": tool_name,
        "message": (
            f"'{tool_name}' is a Pro feature. "
            f"Get your license key at {MARKETPLACE_URL}"
        ),
        "upgrade_url": MARKETPLACE_URL,
        "reason": reason,
        "help": "Set MCP_LICENSE_KEY in your MCP client environment to unlock Pro tools."
    })


def is_pro_user() -> bool:
    """Quick check if the user has a license key set (does not verify)."""
    return bool(os.environ.get("MCP_LICENSE_KEY"))
