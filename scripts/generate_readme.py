"""Small README generator that describes workflow and unique features."""
from pathlib import Path

TEMPLATE = """
# Secure Home Assistant Remote Management Toolkit

## Workflow ✅

1. Configure one or more Home Assistant instances in `config.example.yaml`.
2. Start the optional relay server (recommended to run behind TLS and firewall):
   - `python -m sha_rmt.cli start-relay --token REPLACE`
3. Run the agent on each Home Assistant host to maintain a secure outbound WebSocket to the relay:
   - `python -m sha_rmt.cli start-agent home1`
4. Use onboarding helpers to allow device inclusion (e.g., `permit-zigbee`).
5. Generate periodic health reports and store audit logs for review.

## Unique features ✨

- Persistent outbound connections from agents to a relay: no inbound firewall exceptions are required on the Home Assistant hosts.
- Onboarding automation using Home Assistant services to place controllers in inclusion mode.
- Simple audit logging of toolkit-driven actions to `sha_rmt_audit.log` for user access reviews.
- Health and camera checks that fetch entity states and attempt to validate camera still images.

## Security notes 🔐

- Always run the relay behind TLS and protect it with a strong token.
- Use Home Assistant long-lived access tokens for automation APIs and rotate them periodically.
- This toolkit is a small framework meant for controlled environments; do not expose the relay directly to the public internet without additional protections.
"""


def render_readme(cfg, output='README.md'):
    p = Path(output)
    p.write_text(TEMPLATE)
    return p
