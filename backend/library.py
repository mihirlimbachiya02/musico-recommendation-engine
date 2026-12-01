"""Manage saved tracks, playlists, and play history across storage backends."""

import uuid
from datetime import datetime, timezone

import streamlit as st
from pymongo.errors import PyMongoError

from .local_storage import (
    load_local_library,
    load_local_history,
    load_local_playlists,
    write_local_history,
    write_local_library,
    write_local_playlists,
)
from .navigation import navigate_to


_TRACK_FIELDS = (
    "videoId",
    "title",
    "artist",
    "artist_id",
    "album",
    "album_id",
    "thumb",
)


def _track_payload(track):
    return {key: track[key] for key in _TRACK_FIELDS if key in track}


class LibraryRepository:
    def __init__(
        self,
        user_id,
        library_collection,
        playlists_collection,
        require_database,
        history_collection=None,
    ):
        self.user_id = user_id
        self.library_collection = library_collection
        self.playlists_collection = playlists_collection
        self.require_database = require_database
        self.history_collection = history_collection

    def _database_error(self, message):
        st.session_state.mongo_unavailable = True
        if self.require_database:
            st.error(message)
            return False
        st.warning("MongoDB is unavailable; using this device's data instead.")
        return True

    def get_saved_tracks(self):
        if self.library_collection is not None and not st.session_state.mongo_unavailable:
            try:
                return list(
                    self.library_collection.find({"owner_id": self.user_id})
                    .sort("_id", -1)
                    .limit(50)
                )
            except PyMongoError:
                self._database_error("MongoDB is unavailable. Your account library could not be loaded.")
        if self.require_database:
            st.error("Your account library requires the configured MongoDB database.")
            return []
        return load_local_library()[:50]

    def save_track(self, track):
        video_id = track.get("videoId")
        if not video_id:
            st.error("This track is missing its YouTube Music ID and cannot be saved.")
            return False
        track_data = _track_payload(track)
        if self.library_collection is not None and not st.session_state.mongo_unavailable:
            try:
                self.library_collection.update_one(
                    {"owner_id": self.user_id, "videoId": video_id},
                    {
                        "$set": {**track_data, "owner_id": self.user_id},
                        "$setOnInsert": {
                            "saved_at": datetime.now(timezone.utc).isoformat(),
                            "tags": [],
                        },
                    },
                    upsert=True,
                )
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your track was not saved."):
                    return False
        elif self.require_database:
            st.error("Saving tracks requires the configured MongoDB database.")
            return False

        tracks = load_local_library()
        existing = next(
            (saved for saved in tracks if saved.get("videoId") == video_id),
            None,
        )
        stored_track = {
            **track_data,
            "saved_at": (existing or {}).get(
                "saved_at", datetime.now(timezone.utc).isoformat()
            ),
            "tags": (existing or {}).get("tags", []),
        }
        tracks = [saved for saved in tracks if saved.get("videoId") != video_id]
        tracks.insert(0, stored_track)
        return write_local_library(tracks)

    def set_track_tags(self, video_id, tags):
        cleaned_tags = list(
            dict.fromkeys(
                tag.strip()[:32]
                for tag in tags
                if isinstance(tag, str) and tag.strip()
            )
        )[:8]
        if self.library_collection is not None and not st.session_state.mongo_unavailable:
            try:
                result = self.library_collection.update_one(
                    {"owner_id": self.user_id, "videoId": video_id},
                    {"$set": {"tags": cleaned_tags}},
                )
                if not result.matched_count:
                    st.error("Save this track to your library before adding tags.")
                    return False
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Track tags were not saved."):
                    return False
        elif self.require_database:
            st.error("Updating track tags requires the configured MongoDB database.")
            return False

        tracks = load_local_library()
        track = next(
            (item for item in tracks if item.get("videoId") == video_id),
            None,
        )
        if track is None:
            st.error("Save this track to your library before adding tags.")
            return False
        track["tags"] = cleaned_tags
        return write_local_library(tracks)

    def record_play(self, track):
        if not track.get("videoId"):
            return False
        played_track = {
            **_track_payload(track),
            "owner_id": self.user_id,
            "played_at": datetime.now(timezone.utc).isoformat(),
        }
        if self.history_collection is not None and not st.session_state.mongo_unavailable:
            try:
                self.history_collection.insert_one(played_track)
                overflow = list(
                    self.history_collection.find(
                        {"owner_id": self.user_id},
                        {"_id": 1},
                    )
                    .sort("_id", -1)
                    .skip(100)
                )
                if overflow:
                    self.history_collection.delete_many(
                        {"_id": {"$in": [item["_id"] for item in overflow]}}
                    )
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Listening history was not saved."):
                    return False
        elif self.require_database:
            st.error("Listening history requires the configured MongoDB database.")
            return False

        history = load_local_history()
        history.insert(0, played_track)
        return write_local_history(history[:100])

    def get_recently_played(self, limit=30):
        if self.history_collection is not None and not st.session_state.mongo_unavailable:
            try:
                return [
                    {
                        key: value
                        for key, value in item.items()
                        if key not in {"_id", "owner_id"}
                    }
                    for item in self.history_collection.find(
                        {"owner_id": self.user_id}
                    ).sort("_id", -1).limit(limit)
                ]
            except PyMongoError:
                self._database_error("MongoDB is unavailable. Listening history could not be loaded.")
        if self.require_database:
            st.error("Listening history requires the configured MongoDB database.")
            return []
        return [
            {
                key: value
                for key, value in item.items()
                if key != "owner_id"
            }
            for item in load_local_history()[:limit]
        ]

    def remove_track(self, video_id):
        if self.library_collection is not None and not st.session_state.mongo_unavailable:
            try:
                self.library_collection.delete_one(
                    {"owner_id": self.user_id, "videoId": video_id}
                )
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your library was not changed."):
                    return False
        elif self.require_database:
            st.error("Updating your library requires the configured MongoDB database.")
            return False
        tracks = [saved for saved in load_local_library() if saved.get("videoId") != video_id]
        return write_local_library(tracks)

    def clear_library(self):
        if self.library_collection is not None and not st.session_state.mongo_unavailable:
            try:
                self.library_collection.delete_many({"owner_id": self.user_id})
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your library was not cleared."):
                    return False
        elif self.require_database:
            st.error("Clearing your library requires the configured MongoDB database.")
            return False
        return write_local_library([])

    def get_playlists(self):
        if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
            try:
                return [
                    {key: value for key, value in item.items() if key != "_id"}
                    for item in self.playlists_collection.find(
                        {"owner_id": self.user_id}
                    ).sort("name", 1)
                ]
            except PyMongoError:
                self._database_error("MongoDB is unavailable. Your playlists could not be loaded.")
        if self.require_database:
            st.error("Your playlists require the configured MongoDB database.")
            return []
        return load_local_playlists()

    def create_playlist(self, name, tracks=None):
        cleaned_name = name.strip()
        if not cleaned_name:
            st.error("Enter a name for your playlist.")
            return False
        playlists = self.get_playlists()
        if any(item.get("name", "").casefold() == cleaned_name.casefold() for item in playlists):
            st.error("A playlist with that name already exists.")
            return False
        playlist = {
            "playlist_id": uuid.uuid4().hex,
            "owner_id": self.user_id,
            "name": cleaned_name,
            "tracks": tracks or [],
        }
        if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
            try:
                self.playlists_collection.insert_one(playlist)
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your playlist was not created."):
                    return False
        elif self.require_database:
            st.error("Creating playlists requires the configured MongoDB database.")
            return False
        if self.playlists_collection is None or st.session_state.mongo_unavailable:
            playlists.insert(0, playlist)
            if not write_local_playlists(playlists):
                return False
        st.session_state.active_playlist_id = playlist["playlist_id"]
        navigate_to("playlist", playlist_id=playlist["playlist_id"])
        return True

    def update_playlist(self, playlist_id, **changes):
        playlists = self.get_playlists()
        playlist = next(
            (item for item in playlists if item.get("playlist_id") == playlist_id),
            None,
        )
        if playlist is None:
            st.error("That playlist could not be found.")
            return False
        if "name" in changes:
            new_name = changes["name"].strip()
            if not new_name:
                st.error("Playlist name cannot be empty.")
                return False
            if any(
                item.get("playlist_id") != playlist_id
                and item.get("name", "").casefold() == new_name.casefold()
                for item in playlists
            ):
                st.error("A playlist with that name already exists.")
                return False
            changes["name"] = new_name
        if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
            try:
                result = self.playlists_collection.update_one(
                    {"owner_id": self.user_id, "playlist_id": playlist_id},
                    {"$set": changes},
                )
                if not result.matched_count:
                    st.error("That playlist could not be found.")
                    return False
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your playlist was not updated."):
                    return False
        elif self.require_database:
            st.error("Updating playlists requires the configured MongoDB database.")
            return False
        for item in playlists:
            if item.get("playlist_id") == playlist_id:
                item.update(changes)
                break
        return write_local_playlists(playlists)

    def delete_playlist(self, playlist_id):
        if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
            try:
                result = self.playlists_collection.delete_one(
                    {"owner_id": self.user_id, "playlist_id": playlist_id}
                )
                return result.deleted_count == 1
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. Your playlist was not deleted."):
                    return False
        elif self.require_database:
            st.error("Deleting playlists requires the configured MongoDB database.")
            return False
        playlists = [
            item
            for item in load_local_playlists()
            if item.get("playlist_id") != playlist_id
        ]
        return write_local_playlists(playlists)

    def add_tracks_to_playlists(self, playlist_ids, tracks):
        playlists = self.get_playlists()
        track_by_id = {
            track["videoId"]: track for track in tracks if track.get("videoId")
        }
        if not track_by_id:
            st.error("No valid tracks were selected.")
            return False

        selected_playlists = []
        for playlist_id in playlist_ids:
            playlist = next(
                (item for item in playlists if item.get("playlist_id") == playlist_id),
                None,
            )
            if playlist is None:
                st.error("One of the selected playlists no longer exists.")
                return False
            selected_playlists.append(playlist)

        for playlist in selected_playlists:
            existing_ids = {
                track.get("videoId") for track in playlist.get("tracks", [])
            }
            new_tracks = [
                track
                for video_id, track in track_by_id.items()
                if video_id not in existing_ids
            ]
            if not new_tracks:
                continue
            updated_tracks = playlist.get("tracks", []) + new_tracks
            playlist["tracks"] = updated_tracks
            if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
                try:
                    result = self.playlists_collection.update_one(
                        {
                            "owner_id": self.user_id,
                            "playlist_id": playlist["playlist_id"],
                        },
                        {"$set": {"tracks": updated_tracks}},
                    )
                    if not result.matched_count:
                        st.error("That playlist could not be found.")
                        return False
                    continue
                except PyMongoError:
                    if not self._database_error("MongoDB is unavailable. The tracks were not added."):
                        return False
            elif self.require_database:
                st.error("Adding tracks requires the configured MongoDB database.")
                return False

        if self.playlists_collection is None or st.session_state.mongo_unavailable:
            return write_local_playlists(playlists)
        return True

    def remove_track_from_playlist(self, playlist_id, video_id):
        playlists = self.get_playlists()
        playlist = next(
            (item for item in playlists if item.get("playlist_id") == playlist_id),
            None,
        )
        if playlist is None:
            st.error("That playlist could not be found.")
            return False
        tracks = [
            track
            for track in playlist.get("tracks", [])
            if track.get("videoId") != video_id
        ]
        if self.playlists_collection is not None and not st.session_state.mongo_unavailable:
            try:
                result = self.playlists_collection.update_one(
                    {"owner_id": self.user_id, "playlist_id": playlist_id},
                    {"$set": {"tracks": tracks}},
                )
                if not result.matched_count:
                    st.error("That playlist could not be found.")
                    return False
                return True
            except PyMongoError:
                if not self._database_error("MongoDB is unavailable. The playlist was not updated."):
                    return False
        elif self.require_database:
            st.error("Updating playlists requires the configured MongoDB database.")
            return False
        playlist["tracks"] = tracks
        return write_local_playlists(playlists)
