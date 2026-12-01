from html import escape

import streamlit as st


def _toggle_track_playlist(
    track,
    playlist_id,
    is_in_playlist,
    add_tracks_to_playlists,
    remove_track_from_playlist,
):
    if is_in_playlist:
        updated = remove_track_from_playlist(playlist_id, track["videoId"])
        message = f"Removed {track.get('title', 'track')} from playlist"
    else:
        updated = add_tracks_to_playlists([playlist_id], [track])
        message = f"Added {track.get('title', 'track')} to playlist"
    if updated:
        st.toast(message)


def render_track_playlist_add_panel(
    track,
    key_prefix,
    available_playlists,
    add_tracks_to_playlists,
    excluded_playlist_ids=(),
    force_open=False,
    compact=False,
    remove_track_from_playlist=None,
):
    active_key = "active_track_playlist_add_key"
    if not force_open and st.session_state.get(active_key) != key_prefix:
        return

    playlist_labels = {
        item["playlist_id"]: item.get("name", "Untitled playlist")
        for item in available_playlists
        if item.get("playlist_id") not in excluded_playlist_ids
    }
    if compact:
        playlist_track_ids = {
            playlist.get("playlist_id"): {
                item.get("videoId") for item in playlist.get("tracks", [])
            }
            for playlist in available_playlists
        }
        with st.container(key=f"track_playlist_add_panel_{key_prefix}"):
            with st.container(key=f"library_track_action_options_{track['videoId']}"):
                for playlist_id, label in playlist_labels.items():
                    is_in_playlist = track["videoId"] in playlist_track_ids.get(
                        playlist_id, set()
                    )
                    st.button(
                        f"{'☑' if is_in_playlist else '☐'}  {label}",
                        key=f"row_playlist_option_{key_prefix}_{playlist_id}",
                        use_container_width=True,
                        on_click=_toggle_track_playlist,
                        args=(
                            track,
                            playlist_id,
                            is_in_playlist,
                            add_tracks_to_playlists,
                            remove_track_from_playlist,
                        ),
                    )
        return

    selection_key = f"row_playlist_selection_{key_prefix}"
    picker_count_key = f"row_playlist_picker_count_{key_prefix}"
    st.session_state.setdefault(selection_key, [])
    st.session_state.setdefault(picker_count_key, 0)
    target_playlist_ids = st.session_state[selection_key]
    target_playlist_ids[:] = [
        playlist_id for playlist_id in target_playlist_ids if playlist_id in playlist_labels
    ]

    with st.container(key=f"track_playlist_add_panel_{key_prefix}"):
        if not compact:
            st.markdown(
                '<div class="playlist-add-inline-title">ADD TO PLAYLISTS</div>',
                unsafe_allow_html=True,
            )
        remaining_playlist_ids = [
            playlist_id for playlist_id in playlist_labels if playlist_id not in target_playlist_ids
        ]
        if remaining_playlist_ids:
            remaining_playlist_options = {}
            for playlist_id in remaining_playlist_ids:
                label = playlist_labels[playlist_id]
                if label in remaining_playlist_options:
                    label = f"{label} ({playlist_id[:6]})"
                remaining_playlist_options[label] = playlist_id
            picked_playlist_name = st.selectbox(
                "Choose a playlist",
                options=list(remaining_playlist_options),
                index=None,
                key=f"row_playlist_picker_{key_prefix}_{st.session_state[picker_count_key]}",
                placeholder="Choose a playlist",
                label_visibility="collapsed",
            )
            if picked_playlist_name is not None:
                target_playlist_ids.append(remaining_playlist_options[picked_playlist_name])
                st.session_state[picker_count_key] += 1
                st.rerun()

        if target_playlist_ids:
            selected_names = [playlist_labels[playlist_id] for playlist_id in target_playlist_ids]
            selected_names_text = escape(", ".join(selected_names), quote=True)
            summary_col, remove_col = st.columns([8, 1], gap="small")
            with summary_col:
                st.markdown(
                    f'<div class="playlist-selection-summary" title="Selected: {selected_names_text}">'
                    f"Selected: {selected_names_text}</div>",
                    unsafe_allow_html=True,
                )
            with remove_col:
                if st.button(
                    "X",
                    key=f"row_playlist_remove_last_{key_prefix}",
                    help="Remove the last selected playlist",
                ):
                    target_playlist_ids.pop()
                    st.rerun()

        if st.button(
            "Add to selected",
            key=f"row_playlist_add_selected_{key_prefix}",
            disabled=not target_playlist_ids,
            type="primary",
            use_container_width=True,
        ):
            if add_tracks_to_playlists(target_playlist_ids, [track]):
                st.session_state[selection_key] = []
                st.session_state[active_key] = None
                st.toast(f"Added {track.get('title', 'track')} to selected playlists")
                st.rerun()
        if st.button(
            "Cancel",
            key=f"row_playlist_cancel_{key_prefix}",
            use_container_width=True,
        ):
            st.session_state[selection_key] = []
            st.session_state[active_key] = None
            st.rerun()
