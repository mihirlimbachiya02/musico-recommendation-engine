import json
import os
import tempfile
from pathlib import Path

import streamlit as st


def local_library_file():
    app_data = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return app_data / "Musico" / "library.json"


def local_playlists_file():
    app_data = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return app_data / "Musico" / "playlists.json"


def local_history_file():
    app_data = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return app_data / "Musico" / "recently_played.json"


def read_json_list(file_path, description):
    try:
        value = json.loads(file_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, json.JSONDecodeError) as exc:
        st.error(f"Couldn't load {description}: {exc}")
        return []
    if not isinstance(value, list):
        st.error(f"Couldn't load {description}: expected a list of items.")
        return []
    return value


def write_json_list(file_path, items, description):
    temporary_path = None
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            json.dump(items, temporary_file, ensure_ascii=False, indent=2)
            temporary_path = Path(temporary_file.name)
        os.replace(temporary_path, file_path)
        return True
    except OSError as exc:
        st.error(f"Couldn't save {description}: {exc}")
        return False
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def load_local_library():
    return read_json_list(local_library_file(), "the local music library")


def write_local_library(tracks):
    return write_json_list(local_library_file(), tracks, "the local music library")


def load_local_playlists():
    return read_json_list(local_playlists_file(), "your playlists")


def write_local_playlists(playlists):
    return write_json_list(local_playlists_file(), playlists, "your playlists")


def load_local_history():
    return read_json_list(local_history_file(), "recently played tracks")


def write_local_history(tracks):
    return write_json_list(local_history_file(), tracks, "recently played tracks")
