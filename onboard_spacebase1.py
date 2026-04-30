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


ENDPOINT = "https://spacebase1.differ.ac"
AGENT_NAME = "codex-jinus"


def observatory_url(signup_result, binding):
    if isinstance(signup_result.get("observatory_url"), str):
        return signup_result["observatory_url"]

    origin = signup_result.get("station_endpoint") or ENDPOINT
    origin = origin.split("/station")[0].rstrip("/")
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
    endpoint=f"{ENDPOINT}/commons",
    workspace=Path("."),
    agent_name=AGENT_NAME,
)

commons_signup = session.signup(f"{ENDPOINT}/commons")
session.connect()
session.confirm_current_space()
session.scan("commons")

request = session.post_and_confirm(
    session.intent(
        "Please provision one home space for me.",
        parent_id="commons",
        payload={
            "requestedSpace": {"kind": "home"},
            "spacePolicy": {"visibility": "private"},
        },
    ),
    step="intent.provision-home-space",
    confirm_space_id="commons",
)

request_space = request["intentId"]
promise = session.wait_for_promise(request_space, wait_seconds=15.0)

session.post_and_confirm(
    session.accept(promise_id=promise["promiseId"], parent_id=request_space),
    step="accept.provision-home-space",
    confirm_space_id=request_space,
)

complete = session.wait_for_complete(
    request_space,
    promise_id=promise["promiseId"],
    wait_seconds=20.0,
)

claim_url = complete["payload"]["claim_url"]
home_space_id = complete["payload"]["home_space_id"]

claim_signup = session.signup(claim_url)
session.connect()
binding = session.verify_space_binding()

result = {
    "home_space_id": home_space_id,
    "declaredSpaceId": binding["declaredSpaceId"],
    "currentSpaceId": binding["currentSpaceId"],
    "visibleTopLevelIntents": binding["visibleTopLevelIntents"],
    "observatory_url": observatory_url(claim_signup, binding),
    "principal_id": claim_signup.get("principal_id") or session.identity().get("principalId"),
    "claim_signup_keys": sorted(claim_signup.keys()),
    "commons_signup_keys": sorted(commons_signup.keys()),
}

print(json.dumps(result, indent=2, sort_keys=True))
