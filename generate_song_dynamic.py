import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


API_URL = "https://api.elevenlabs.io/v1/music"


def slugify(text: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return value[:64] or "generated-song"


def build_music_prompt(user_prompt: str, duration_seconds: int) -> str:
    """Turn a short idea into a dynamic music-generation prompt."""
    clean_prompt = user_prompt.strip()

    agent_brief = {
        "creative_director": (
            "Make the track feel energetic, polished, and crowd-ready while staying original."
        ),
        "lyricist": (
            "Write chantable, simple vocal hooks if vocals fit the prompt. Avoid real club names, "
            "real artist names, copyrighted lyrics, or direct references to existing songs."
        ),
        "songwriter": (
            "Use a clear structure: intro, verse or chant, pre-chorus lift, big chorus, bridge, final chorus."
        ),
        "drummer": (
            "Use stadium drums, claps, tom fills, and a driving pulse that can support a sports highlight reel."
        ),
        "conductor": (
            "Blend the agents into one coherent finished song with strong dynamics and a memorable ending."
        ),
    }

    if "fifa" in clean_prompt.lower() or "club" in clean_prompt.lower():
        style_hint = (
            "Style direction: original football club anthem for a video-game-style menu or stadium reveal. "
            "Use uplifting brass, crowd claps, punchy drums, bass movement, and a chant-like chorus. "
            "Do not imitate any real FIFA soundtrack, club anthem, artist, or existing copyrighted song."
        )
    else:
        style_hint = (
            "Style direction: interpret the user theme freely while making it feel like a complete original song."
        )

    return f"""
Create a complete original song from this user theme:
"{clean_prompt}"

Length target: about {duration_seconds} seconds.

{style_hint}

Multi-agent music brief:
- Creative Director: {agent_brief["creative_director"]}
- Lyricist: {agent_brief["lyricist"]}
- Songwriter: {agent_brief["songwriter"]}
- Drummer: {agent_brief["drummer"]}
- Conductor: {agent_brief["conductor"]}

Production requirements:
- Full song, not a loop.
- Strong intro within the first 5 seconds.
- Clear main hook.
- Dynamic build into the final section.
- Studio-quality mix.
- If vocals are used, make them intelligible and suitable for a crowd singalong.
""".strip()


def generate_song(
    prompt: str,
    output_path: Path,
    duration_seconds: int,
    output_format: str,
    model_id: str,
) -> None:
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("Set ELEVENLABS_API_KEY before running this script.")

    body = {
        "prompt": build_music_prompt(prompt, duration_seconds),
        "music_length_ms": duration_seconds * 1000,
        "model_id": model_id,
        "force_instrumental": False,
    }

    encoded_body = json.dumps(body).encode("utf-8")
    url = f"{API_URL}?{urllib.parse.urlencode({'output_format': output_format})}"
    request = urllib.request.Request(
        url,
        data=encoded_body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "xi-api-key": api_key,
        },
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    started = time.time()
    with urllib.request.urlopen(request, timeout=300) as response:
        with output_path.open("wb") as audio_file:
            while True:
                chunk = response.read(1024 * 64)
                if not chunk:
                    break
                audio_file.write(chunk)

    elapsed = time.time() - started
    print(f"Generated: {output_path}")
    print(f"Elapsed: {elapsed:.1f}s")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a dynamic song from a prompt using ElevenLabs Music API."
    )
    parser.add_argument(
        "prompt",
        nargs="+",
        help='Song idea, for example: "fifa club anthem for a new team called Solar FC"',
    )
    parser.add_argument("--seconds", type=int, default=60, help="Song length, 3 to 600 seconds.")
    parser.add_argument("--out", type=Path, help="Output MP3 path.")
    parser.add_argument("--model", default="music_v1", help="ElevenLabs music model id.")
    parser.add_argument(
        "--format",
        default="mp3_44100_128",
        help="Output format, for example mp3_44100_128.",
    )

    args = parser.parse_args()
    user_prompt = " ".join(args.prompt)
    duration = max(3, min(600, args.seconds))
    output_path = args.out or Path(f"{slugify(user_prompt)}.mp3")

    try:
        generate_song(
            prompt=user_prompt,
            output_path=output_path,
            duration_seconds=duration,
            output_format=args.format,
            model_id=args.model,
        )
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        print(f"ElevenLabs API error ({error.code}): {detail}", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
