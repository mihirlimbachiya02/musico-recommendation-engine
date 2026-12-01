"""Search YouTube Music and prepare track, artist, album, and mix data."""

import streamlit as st

from .database import get_yt


def get_track_details(track):
    artists = track.get("artists") or []
    artist = artists[0].get("name", "Unknown Artist") if artists else "Unknown Artist"
    thumbnails = track.get("thumbnails") or []
    thumb = thumbnails[-1].get("url", "") if thumbnails else ""
    album = track.get("album") or {}
    return {
        "item_type": "track",
        "videoId": track.get("videoId", ""),
        "title": track.get("title", "Unknown Track"),
        "artist": artist,
        "artist_id": artists[0].get("id", "") if artists else "",
        "album": album.get("name", ""),
        "album_id": album.get("id", ""),
        "thumb": thumb,
    }


def search_tracks(query, filter_type="songs", language="Any language"):
    if not query.strip():
        return []
    try:
        search_query = query.strip()
        language_prefixes = {
            "English": "English",
            "Hindi": "Hindi",
            "Gujarati": "Gujarati",
            "Punjabi": "Punjabi",
            "Tamil": "Tamil",
            "Telugu": "Telugu",
            "Bengali": "Bengali",
            "Marathi": "Marathi",
            "Kannada": "Kannada",
            "Malayalam": "Malayalam",
        }
        if language in language_prefixes:
            search_query = f"{language_prefixes[language]} {search_query}"

        results = get_yt().search(
            search_query,
            filter=filter_type,
            limit=12,
        )
        normalized = []
        for result in results:
            if filter_type == "artists":
                thumbnails = result.get("thumbnails") or []
                normalized.append(
                    {
                        "item_type": "artist",
                        "browse_id": result.get("browseId", ""),
                        "title": result.get("artist") or result.get("title", "Unknown Artist"),
                        "artist": result.get("artist") or result.get("title", "Unknown Artist"),
                        "thumb": thumbnails[-1].get("url", "") if thumbnails else "",
                    }
                )
            elif filter_type == "albums":
                thumbnails = result.get("thumbnails") or []
                artists = result.get("artists") or []
                normalized.append(
                    {
                        "item_type": "album",
                        "browse_id": result.get("browseId", ""),
                        "title": result.get("title", "Unknown Album"),
                        "artist": artists[0].get("name", "Unknown Artist") if artists else "Unknown Artist",
                        "thumb": thumbnails[-1].get("url", "") if thumbnails else "",
                    }
                )
            elif result.get("videoId"):
                normalized.append(get_track_details(result))
        return normalized
    except Exception:
        st.error("We couldn't reach YouTube Music. Please check your connection and try again.")
        return []


@st.cache_data(ttl=900, show_spinner=False)
def get_artist_details(artist_id):
    artist = get_yt().get_artist(artist_id)
    songs = (artist.get("songs") or {}).get("results", []) or []
    albums_section = artist.get("albums") or {}
    return {
        "name": artist.get("name", "Unknown Artist"),
        "description": artist.get("description", ""),
        "thumb": (artist.get("thumbnails") or [{}])[-1].get("url", ""),
        "tracks": [get_track_details(track) for track in songs if track.get("videoId")],
        "albums": [
            {
                "browse_id": album.get("browseId", ""),
                "title": album.get("title", "Unknown Album"),
                "artist": (album.get("artists") or [{}])[0].get("name", artist.get("name", "Unknown Artist")),
                "thumb": (album.get("thumbnails") or [{}])[-1].get("url", ""),
            }
            for album in (albums_section.get("results", []) or [])
            if album.get("browseId")
        ],
    }


@st.cache_data(ttl=900, show_spinner=False)
def get_album_details(album_id):
    album = get_yt().get_album(album_id)
    return {
        "title": album.get("title", "Unknown Album"),
        "artist": (album.get("artists") or [{}])[0].get("name", "Unknown Artist"),
        "thumb": (album.get("thumbnails") or [{}])[-1].get("url", ""),
        "tracks": [
            get_track_details(track)
            for track in (album.get("tracks", []) or [])
            if track.get("videoId")
        ],
    }


def get_daily_mix(saved_tracks, recently_played):
    seeds = []
    seen = set()
    for track in [*recently_played, *saved_tracks]:
        video_id = track.get("videoId")
        if video_id and video_id not in seen:
            seen.add(video_id)
            seeds.append(track)
        if len(seeds) >= 3:
            break
    if not seeds:
        return []

    recommendations = []
    recommendation_ids = set(seen)
    for seed in seeds:
        for track in get_recommendations(
            seed.get("title", ""),
            seed.get("artist", ""),
            seed.get("videoId", ""),
        ):
            if track["videoId"] not in recommendation_ids:
                recommendation_ids.add(track["videoId"])
                recommendations.append(track)
            if len(recommendations) >= 12:
                return recommendations
    return recommendations


@st.cache_data(ttl=900, show_spinner=False)
def get_home_tracks():
    tracks = get_yt().search("popular songs", filter="songs", limit=12)
    seen_video_ids = set()
    home_tracks = []
    for result in tracks:
        video_id = result.get("videoId")
        if not video_id or video_id in seen_video_ids:
            continue
        seen_video_ids.add(video_id)
        home_tracks.append(get_track_details(result))
    return home_tracks


@st.cache_data(ttl=600, show_spinner=False)
def get_recommendations(title, artist, selected_video_id):
    candidates = []
    queries = [f"songs by {artist}", f"{title} {artist}"]
    seen_video_ids = {selected_video_id}

    for query in queries:
        for result in get_yt().search(query, filter="songs", limit=20):
            video_id = result.get("videoId")
            if not video_id or video_id in seen_video_ids:
                continue
            seen_video_ids.add(video_id)
            candidates.append(get_track_details(result))
            if len(candidates) >= 8:
                return candidates
    return candidates
