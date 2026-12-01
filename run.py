import os
import sys
from pathlib import Path

from backend.env_config import load_env_file, render_streamlit_secrets


ROOT = Path(__file__).resolve().parent


def main():
    load_env_file(ROOT / ".env")

    secrets_content = render_streamlit_secrets(os.environ)
    if (
        os.environ.get("MUSICO_DEV_AUTH_BYPASS", "").strip() != "1"
        and "[auth]" not in secrets_content
    ):
        required_auth_variables = (
            "GOOGLE_REDIRECT_URI",
            "GOOGLE_COOKIE_SECRET",
            "GOOGLE_CLIENT_ID",
            "GOOGLE_CLIENT_SECRET",
            "GOOGLE_SERVER_METADATA_URL",
        )
        missing_variables = [
            name for name in required_auth_variables if not os.environ.get(name)
        ]
        raise RuntimeError(
            "Google sign-in settings are missing from the environment or .env: "
            + ", ".join(missing_variables)
        )

    streamlit_directory = ROOT / ".streamlit"
    streamlit_directory.mkdir(exist_ok=True)
    secrets_file = streamlit_directory / "secrets.toml"
    secrets_file.write_text(secrets_content, encoding="utf-8")

    from streamlit.web.cli import main as streamlit_main

    sys.argv = [
        "streamlit",
        "run",
        str(ROOT / "app.py"),
        *sys.argv[1:],
    ]
    streamlit_main()


if __name__ == "__main__":
    main()
