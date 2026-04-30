import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from generate_song_dynamic import generate_song, slugify


ROOT = Path(__file__).resolve().parent
GENERATED_DIR = ROOT / "generated"


class SongDemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/generate-song":
            self._send_json(404, {"error": "Unknown endpoint."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            prompt = str(payload.get("prompt", "")).strip()
            seconds = int(payload.get("seconds", 45))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON body."})
            return

        if not prompt:
            self._send_json(400, {"error": "Prompt is required."})
            return

        seconds = max(3, min(600, seconds))
        output_name = f"{slugify(prompt)}-{seconds}s.mp3"
        output_path = GENERATED_DIR / output_name

        try:
            generate_song(
                prompt=prompt,
                output_path=output_path,
                duration_seconds=seconds,
                output_format="mp3_44100_128",
                model_id="music_v1",
            )
        except Exception as error:
            self._send_json(500, {"error": str(error)})
            return

        self._send_json(
            200,
            {
                "audioUrl": f"/generated/{output_name}",
                "fileName": output_name,
                "seconds": seconds,
            },
        )


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), SongDemoHandler)
    print("Song demo running at http://127.0.0.1:8000")
    print("Set ELEVENLABS_API_KEY before generating new songs.")
    threading.Thread(target=server.serve_forever, daemon=False).start()


if __name__ == "__main__":
    main()
