import random
from html import escape

import streamlit as st


def _set_playlist_track_action(playlist_id, video_id, action):
    current_key = f"playlist_track_action_{playlist_id}_{video_id}"
    for key in list(st.session_state.keys()):
        if key.startswith("playlist_track_action_") and key != current_key:
            st.session_state[key] = None
    st.session_state[current_key] = action


def render(actions):
    get_playlists = actions.get_playlists
    open_playlists = actions.open_playlists
    remove_track_from_playlist = actions.remove_track_from_playlist
    add_tracks_to_playlists = actions.add_tracks_to_playlists

    playlists = get_playlists()
    active_playlist = next(
        (
            item for item in playlists
            if item.get("playlist_id") == st.session_state.active_playlist_id
        ),
        None,
    )
    st.button("← All playlists", key="back_to_playlists", on_click=open_playlists)
    if active_playlist is None:
        st.info("This playlist no longer exists.")
        if st.button("Create or browse playlists", key="browse_playlists"):
            open_playlists()
            st.rerun()
    else:
        playlist_id = active_playlist["playlist_id"]
        playlist_tracks = active_playlist.get("tracks", [])
        st.markdown(
            f"""
            <div class="playlist-detail-header">
                <div class="playlist-cover large">♫</div>
                <div>
                    <span class="eyebrow">PLAYLIST</span>
                    <h1>{escape(active_playlist.get('name', 'Untitled playlist'))}</h1>
                    <p>{len(playlist_tracks)} {'song' if len(playlist_tracks) == 1 else 'songs'}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if playlist_tracks and st.button(
            "🎲  Play a random track",
            key=f"playlist_random_{playlist_id}",
            type="primary",
        ):
            actions.play_track(random.choice(playlist_tracks))
            st.rerun()
        st.markdown('<div class="section-heading"><span>TRACKS</span></div>', unsafe_allow_html=True)
        if not playlist_tracks:
            st.info("This playlist is empty. Search for songs and add them from the player.")
        else:
            for track in playlist_tracks:
                add_playlist_key = f"playlist_{playlist_id}_{track['videoId']}"
                with st.container(key=f"playlist_track_{playlist_id}_{track['videoId']}"):
                    track_col, actions_col = st.columns([6.7, 3.3], gap="small")
                    with track_col:
                        st.markdown(
                            f"""
                            <div class="playlist-track">
                                <img src="{escape(track.get('thumb', ''), quote=True)}" alt="">
                                <div><strong>{escape(track.get('title', 'Unknown track'))}</strong>
                                <span>{escape(track.get('artist', 'Unknown Artist'))}</span></div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with actions_col:
                        play_col, menu_col, remove_col = st.columns(3, gap="small")
                        with play_col:
                            if st.button(
                                "▶",
                                key=f"playlist_play_{playlist_id}_{track['videoId']}",
                                help="Play track",
                                use_container_width=True,
                            ):
                                actions.play_track(track)
                                st.rerun()
                        with menu_col:
                            action_key = f"playlist_track_action_{playlist_id}_{track['videoId']}"
                            is_menu_open = st.session_state.get(action_key) is not None
                            if st.button(
                                "⋮",
                                key=f"playlist_track_more_{playlist_id}_{track['videoId']}",
                                help=f"Track options for {track.get('title', 'this track')}",
                                use_container_width=True,
                            ):
                                _set_playlist_track_action(
                                    playlist_id,
                                    track["videoId"],
                                    None if is_menu_open else "menu",
                                )
                                st.rerun()
                        with remove_col:
                            if st.button(
                                "×",
                                key=f"playlist_remove_{playlist_id}_{track['videoId']}",
                                help="Remove from playlist",
                                use_container_width=True,
                            ):
                                if remove_track_from_playlist(playlist_id, track["videoId"]):
                                    st.rerun()
                    action_key = f"playlist_track_action_{playlist_id}_{track['videoId']}"
                    selected_action = st.session_state.get(action_key)
                    if selected_action == "menu":
                        with st.container(key=f"playlist_track_menu_{playlist_id}_{track['videoId']}"):
                            if st.button(
                                "＋  Add to queue",
                                key=f"playlist_track_menu_queue_{playlist_id}_{track['videoId']}",
                                use_container_width=True,
                            ):
                                actions.enqueue_track(track)
                                st.session_state[action_key] = None
                                st.rerun()
                            if st.button(
                                "▤  Add to playlists",
                                key=f"playlist_track_menu_playlists_{playlist_id}_{track['videoId']}",
                                use_container_width=True,
                                disabled=not any(
                                    item.get("playlist_id") != playlist_id for item in playlists
                                ),
                            ):
                                _set_playlist_track_action(
                                    playlist_id,
                                    track["videoId"],
                                    "playlists",
                                )
                                st.rerun()
                    elif selected_action == "playlists":
                        with st.container(key=f"playlist_track_menu_{playlist_id}_{track['videoId']}"):
                            actions.render_track_playlist_add_panel(
                                track,
                                add_playlist_key,
                                playlists,
                                add_tracks_to_playlists,
                                force_open=True,
                                compact=True,
                                remove_track_from_playlist=remove_track_from_playlist,
                                excluded_playlist_ids=(playlist_id,),
                            )
