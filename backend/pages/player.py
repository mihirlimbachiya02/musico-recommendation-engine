from html import escape

import streamlit as st


def render(actions):
    return_to_home = actions.return_to_home
    get_saved_tracks = actions.get_saved_tracks
    save_track_from_button = actions.save_track_from_button
    get_playlists = actions.get_playlists
    add_tracks_to_playlists = actions.add_tracks_to_playlists
    get_recommendations = actions.get_recommendations
    navigate_to = actions.navigate_to
    listen_to_track = actions.listen_to_track
    enqueue_track = actions.enqueue_track
    record_play = actions.record_play

    st.button("← Back to Home", key="back_to_home", on_click=return_to_home)
    if not st.session_state.results:
        st.info("No tracks found for that search. Try another query.")
    else:
        selected = st.session_state.selected_track or st.session_state.results[0]
        if st.session_state.get("last_history_video_id") != selected.get("videoId"):
            if record_play(selected):
                st.session_state.last_history_video_id = selected.get("videoId")
        st.markdown('<div id="now-playing-anchor"></div>', unsafe_allow_html=True)
        if st.session_state.pop("scroll_to_now_playing", False):
            st.components.v1.html(
                """
                <script>
                const appWindow = window.parent;
                appWindow.requestAnimationFrame(() => {
                    const playerAnchor = appWindow.document.getElementById("now-playing-anchor");
                    if (playerAnchor) {
                        playerAnchor.scrollIntoView({ behavior: "smooth", block: "start" });
                    }
                });
                </script>
                """,
                height=0,
            )
        st.markdown('<div class="section-heading"><span>NOW PLAYING</span></div>', unsafe_allow_html=True)

        image_col, player_col = st.columns([1, 1.35], gap="large")
        selected_title = escape(selected.get("title", "Unknown track"))
        selected_artist = escape(selected.get("artist", "Unknown Artist"))
        selected_thumb = escape(selected.get("thumb", ""), quote=True)
        with image_col:
            st.markdown(
                f"""
                <section class="player-track-hero">
                    <div class="track-meta">
                        <span class="track-type">SONG • MUSIC VIDEO</span>
                        <h2>{selected_title}</h2>
                        <p>{selected_artist}</p>
                    </div>
                    <div class="now-art">
                        <img src="{selected_thumb}" alt="{selected_title}">
                        <div class="now-art-glow"></div>
                    </div>
                </section>
                """,
                unsafe_allow_html=True,
            )
            if any(song["videoId"] == selected["videoId"] for song in get_saved_tracks()):
                st.button(
                    "✓  Saved to your library",
                    key=f"save_{selected['videoId']}",
                    disabled=True,
                    use_container_width=True,
                )
            else:
                st.button(
                    "♥  Save to your library",
                    key=f"save_{selected['videoId']}",
                    use_container_width=True,
                    on_click=save_track_from_button,
                    args=(selected,),
                )

            available_playlists = get_playlists()
            if available_playlists:
                playlist_labels = {
                    item["playlist_id"]: item.get("name", "Untitled playlist")
                    for item in available_playlists
                }
                with st.container(key=f"track_playlist_controls_{selected['videoId']}"):
                    selection_key = f"track_playlist_selection_{selected['videoId']}"
                    picker_count_key = f"track_playlist_picker_count_{selected['videoId']}"
                    st.session_state.setdefault(selection_key, [])
                    st.session_state.setdefault(picker_count_key, 0)
                    target_playlist_ids = st.session_state[selection_key]
                    target_playlist_ids[:] = [
                        playlist_id for playlist_id in target_playlist_ids if playlist_id in playlist_labels
                    ]
                    remaining_playlist_ids = [
                        playlist_id
                        for playlist_id in playlist_labels
                        if playlist_id not in target_playlist_ids
                    ]
                    if remaining_playlist_ids:
                        remaining_playlist_options = {}
                        for playlist_id in remaining_playlist_ids:
                            label = playlist_labels[playlist_id]
                            if label in remaining_playlist_options:
                                label = f"{label} ({playlist_id[:6]})"
                            remaining_playlist_options[label] = playlist_id
                        picked_playlist_name = st.selectbox(
                            "Add this track to",
                            options=list(remaining_playlist_options),
                            index=None,
                            key=(
                                f"track_playlist_picker_{selected['videoId']}_"
                                f"{st.session_state[picker_count_key]}"
                            ),
                            placeholder="Choose a playlist",
                        )
                        if picked_playlist_name is not None:
                            picked_playlist_id = remaining_playlist_options[picked_playlist_name]
                            target_playlist_ids.append(picked_playlist_id)
                            st.session_state[picker_count_key] += 1
                            st.rerun()
                    else:
                        st.caption("All playlists are selected.")

                    if target_playlist_ids:
                        selected_names = [
                            playlist_labels.get(playlist_id, "Playlist")
                            for playlist_id in target_playlist_ids
                        ]
                        selected_names_text = ", ".join(selected_names)
                        selected_summary = escape(
                            f"Selected: {selected_names_text}",
                            quote=True,
                        )
                        selection_col, clear_col = st.columns([5, 1], gap="small")
                        with selection_col:
                            st.markdown(
                                f'<div class="playlist-selection-summary" '
                                f'title="{selected_summary}">{selected_summary}</div>',
                                unsafe_allow_html=True,
                            )
                        with clear_col:
                            if st.button(
                                "X",
                                key=f"clear_track_playlists_{selected['videoId']}",
                                help="Remove the last selected playlist",
                            ):
                                target_playlist_ids.pop()
                                st.rerun()
                    if st.button(
                        "Add to selected playlists",
                        key=f"add_to_playlists_{selected['videoId']}",
                        disabled=not target_playlist_ids,
                        use_container_width=True,
                    ):
                        if add_tracks_to_playlists(target_playlist_ids, [selected]):
                            st.session_state[selection_key] = []
                            st.toast("Track added to selected playlists")
                            st.rerun()
            else:
                st.caption("Create a playlist to organize this track.")
            st.button(
                "＋  Add to play queue",
                key=f"player_queue_{selected['videoId']}",
                use_container_width=True,
                on_click=enqueue_track,
                args=(selected,),
            )

        with player_col:
            with st.container(key="player_video"):
                st.components.v1.iframe(
                    f"https://www.youtube.com/embed/{selected['videoId']}?playsinline=1&controls=1&rel=0",
                    height=360,
                    scrolling=False,
                )
            st.markdown(
                '<div class="player-embed-caption">'
                "Full-track playback uses YouTube's official player. "
                "Some uploads block playback when embedded."
                "</div>",
                unsafe_allow_html=True,
            )
            related_col, album_col = st.columns(2)
            with related_col:
                if selected.get("artist_id"):
                    st.button(
                        "Explore artist",
                        key=f"explore_artist_{selected['videoId']}",
                        help=f"Explore {selected.get('artist', 'artist')}",
                        use_container_width=True,
                        on_click=actions.open_artist,
                        args=(selected["artist_id"], selected.get("artist", "")),
                    )
            with album_col:
                if selected.get("album_id"):
                    st.button(
                        "Open album",
                        key=f"explore_album_{selected['videoId']}",
                        help=f"Open {selected.get('album', 'album')}",
                        use_container_width=True,
                        on_click=actions.open_album,
                        args=(selected["album_id"], selected.get("album", "")),
                    )
            if st.button(
                "Find another full-track upload",
                key=f"alternate_{selected['videoId']}",
                use_container_width=True,
            ):
                alternatives = get_recommendations(
                    selected["title"],
                    selected["artist"],
                    selected["videoId"],
                )
                if alternatives:
                    st.session_state.results = alternatives
                    st.session_state.selected_track = alternatives[0]
                    st.session_state.results_query = f"{selected['title']} {selected['artist']}"
                    navigate_to(
                        "results",
                        query=st.session_state.results_query,
                        track_id=alternatives[0]["videoId"],
                    )
                    st.rerun()
                else:
                    st.warning("No alternate uploads were found. Try another search.")

        st.markdown('<div class="section-heading"><span>SEARCH RESULTS</span></div>', unsafe_allow_html=True)
        with st.container(key="player_search_results_grid"):
            result_columns = st.columns(4)
            for index, track in enumerate(st.session_state.results):
                with result_columns[index % 4]:
                    st.markdown(
                        f"""
                        <div class="track-card">
                            <img src="{escape(track.get('thumb', ''), quote=True)}" alt="{escape(track.get('title', 'Unknown track'), quote=True)}">
                            <strong>{escape(track.get('title', 'Unknown track')[:42])}</strong>
                            <span>{escape(track.get('artist', 'Unknown Artist')[:40])}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if st.button("Play", key=f"result_{index}_{track['videoId']}", use_container_width=True):
                        st.session_state.selected_track = track
                        st.session_state.scroll_to_now_playing = True
                        navigate_to(
                            "results",
                            query=st.session_state.results_query,
                            track_id=track["videoId"],
                        )
                        st.rerun()
                    st.button(
                        "＋ Queue",
                        key=f"result_queue_{index}_{track['videoId']}",
                        use_container_width=True,
                        on_click=enqueue_track,
                        args=(track,),
                    )

        st.markdown('<div class="section-heading"><span>MORE LIKE THIS</span></div>', unsafe_allow_html=True)
        try:
            recommendations = get_recommendations(
                selected["title"],
                selected["artist"],
                selected["videoId"],
            )
        except Exception as exc:
            recommendations = []
            st.warning(f"Couldn't load recommendations right now: {exc}")

        if recommendations:
            with st.container(key="player_recommendations_grid"):
                recommendation_columns = st.columns(4)
                for index, track in enumerate(recommendations):
                    with recommendation_columns[index % 4]:
                        st.markdown(
                            f"""
                            <div class="track-card">
                                <img src="{escape(track.get('thumb', ''), quote=True)}" alt="{escape(track.get('title', 'Unknown track'), quote=True)}">
                                <strong>{escape(track.get('title', 'Unknown track')[:42])}</strong>
                                <span>{escape(track.get('artist', 'Unknown Artist')[:40])}</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        if st.button("Listen", key=f"rec_{track['videoId']}", use_container_width=True):
                            listen_to_track(track)
                            st.rerun()
                        st.button(
                            "＋ Queue",
                            key=f"rec_queue_{track['videoId']}",
                            use_container_width=True,
                            on_click=enqueue_track,
                            args=(track,),
                        )
        else:
            st.info("No similar songs were found. Try another search to discover more music.")
