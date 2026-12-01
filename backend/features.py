"""Saved-track tags and sorting helpers shared by library views."""

TRACK_TAG_OPTIONS = (
    "Favorites",
    "Listen later",
    "Workout",
    "Focus",
    "Chill",
    "Party",
)


def sort_tracks(tracks, sort_by):
    if sort_by == "Title":
        return sorted(tracks, key=lambda track: track.get("title", "").casefold())
    if sort_by == "Artist":
        return sorted(tracks, key=lambda track: track.get("artist", "").casefold())
    return sorted(
        tracks,
        key=lambda track: str(track.get("saved_at", "")),
        reverse=True,
    )
