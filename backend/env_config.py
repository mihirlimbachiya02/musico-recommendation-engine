import json
import os
import re
import shlex
from pathlib import Path


_ENV_KEY_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_AUTH_VARIABLES = {
    "redirect_uri": "GOOGLE_REDIRECT_URI",
    "cookie_secret": "GOOGLE_COOKIE_SECRET",
    "client_id": "GOOGLE_CLIENT_ID",
    "client_secret": "GOOGLE_CLIENT_SECRET",
    "server_metadata_url": "GOOGLE_SERVER_METADATA_URL",
}


def load_env_file(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        return

    for line_number, raw_line in enumerate(
        file_path.read_text(encoding="utf-8-sig").splitlines(),
        start=1,
    ):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()

        key, separator, value = line.partition("=")
        key = key.strip()
        if not separator or not _ENV_KEY_PATTERN.fullmatch(key):
            raise ValueError(f"Invalid .env entry on line {line_number}.")

        value = value.strip()
        if value.startswith(("'", '"')):
            try:
                parsed_values = shlex.split(value, comments=True, posix=True)
            except ValueError as exc:
                raise ValueError(f"Invalid quoted value on .env line {line_number}.") from exc
            if len(parsed_values) != 1:
                raise ValueError(f"Invalid quoted value on .env line {line_number}.")
            value = parsed_values[0]
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()

        os.environ.setdefault(key, value)


def render_streamlit_secrets(environment):
    lines = []
    mongo_uri = environment.get("MONGO_URI")
    if mongo_uri:
        lines.append(f"MONGO_URI = {json.dumps(mongo_uri)}")

    auth_values = {
        config_key: environment.get(env_key)
        for config_key, env_key in _AUTH_VARIABLES.items()
    }
    if all(auth_values.values()):
        lines.extend(
            [
                "",
                "[auth]",
                f"redirect_uri = {json.dumps(auth_values['redirect_uri'])}",
                f"cookie_secret = {json.dumps(auth_values['cookie_secret'])}",
                "",
                "[auth.google]",
                f"client_id = {json.dumps(auth_values['client_id'])}",
                f"client_secret = {json.dumps(auth_values['client_secret'])}",
                f"server_metadata_url = {json.dumps(auth_values['server_metadata_url'])}",
            ]
        )

    return "\n".join(lines) + ("\n" if lines else "")
