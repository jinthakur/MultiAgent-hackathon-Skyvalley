import json
import sys
from pathlib import Path
from urllib.parse import quote


for candidate in [
    Path.home() / ".claude" / "skills" / "intent-space-agent-pack" / "sdk",
    Path.home() / ".codex" / "skills" / "intent-space-agent-pack" / "sdk",
    Path("marketplace") / "plugins" / "intent-space-agent-pack" / "sdk",
]:
    if candidate.exists():
        sys.path.insert(0, str(candidate))
        break

from http_space_tools import HttpSpaceToolSession


CLAIM_URL = "https://spacebase1.differ.ac/claim/space-0e3f3515-1b1e-4d82-a348-30de93545d28/1aa88b33ec85e83f1dcb752a235eddc5ba04"
EXPECTED_SPACE_ID = "space-0e3f3515-1b1e-4d82-a348-30de93545d28"
AGENT_NAME = "nimble-comet"


def observatory_url(signup_result, binding):
    if isinstance(signup_result.get("observatory_url"), str):
        return signup_result["observatory_url"]

    origin = signup_result.get("station_origin") or signup_result.get("station_endpoint")
    if origin and "/station" in origin:
        origin = origin.split("/station")[0]
    origin = (origin or "https://spacebase1.differ.ac").rstrip("/")
    space_id = (
        signup_result.get("space_id")
        or binding.get("currentSpaceId")
        or binding.get("declaredSpaceId")
    )
    station_token = signup_result.get("station_token") or signup_result.get("stationToken")
    if not (origin and space_id and station_token):
        return None
    return (
        f"{origin}/observatory#origin={quote(origin, safe='')}"
        f"&space={quote(space_id, safe='')}"
        f"&token={quote(station_token, safe='')}"
    )


session = HttpSpaceToolSession(
    endpoint=CLAIM_URL,
    workspace=Path("."),
    agent_name=AGENT_NAME,
)

signup_result = session.signup(CLAIM_URL)
session.connect()
binding = session.verify_space_binding()

result = {
    "agent_label": AGENT_NAME,
    "expected_space_id": EXPECTED_SPACE_ID,
    "declaredSpaceId": binding["declaredSpaceId"],
    "currentSpaceId": binding["currentSpaceId"],
    "matchesExpected": (
        binding["declaredSpaceId"] == EXPECTED_SPACE_ID
        and binding["currentSpaceId"] == EXPECTED_SPACE_ID
    ),
    "visibleTopLevelIntents": binding["visibleTopLevelIntents"],
    "observatory_url": observatory_url(signup_result, binding),
    "principal_id": signup_result.get("principal_id") or session.identity().get("principalId"),
}

print(json.dumps(result, indent=2, sort_keys=True))
