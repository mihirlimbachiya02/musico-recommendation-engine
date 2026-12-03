from html import escape
import json

import streamlit as st


def _render_background_player_controls(
    track,
    bootstrap_video_id,
    autoplay,
    actions,
):
    title = escape(str(track.get("title", "Unknown track")))
    artist = escape(str(track.get("artist", "Unknown Artist")))
    thumbnail = escape(str(track.get("thumb", "")), quote=True)
    controls_html = f"""
        <style>
            html, body {{
                margin: 0;
                padding: 0;
                overflow: hidden;
                background: transparent;
                color: #f7f7fa;
                font-family: "DM Sans", sans-serif;
            }}
            .background-player {{
                box-sizing: border-box;
                display: grid;
                width: 100%;
                min-height: 106px;
                grid-template-columns: 48px minmax(0, 1fr);
                grid-template-areas:
                    "art meta"
                    "art controls";
                align-items: center;
                column-gap: 0.65rem;
                row-gap: 0.2rem;
                padding: 0.55rem 0.7rem;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                background: linear-gradient(140deg, #1d1e29, #111219);
                box-shadow: 0 12px 36px rgba(0, 0, 0, 0.4);
            }}
            .background-player img {{
                grid-area: art;
                width: 48px;
                height: 48px;
                border-radius: 10px;
                object-fit: cover;
            }}
            .background-player-meta {{
                grid-area: meta;
                min-width: 0;
            }}
            .background-player-title,
            .background-player-artist {{
                display: block;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
            }}
            .background-player-title {{
                font-size: 0.85rem;
                font-weight: 700;
            }}
            .background-player-artist,
            .background-player-state {{
                color: #a4a6b3;
                font-size: 0.7rem;
            }}
            .background-player-state {{
                display: block;
                margin-top: 0.1rem;
            }}
            .background-player-controls {{
                grid-area: controls;
                display: flex;
                min-width: 0;
                align-items: center;
                justify-content: space-between;
                gap: 0.4rem;
            }}
            .background-player-transport,
            .background-player-volume {{
                display: flex;
                align-items: center;
                gap: 0.35rem;
            }}
            .background-player-button {{
                display: grid;
                width: 30px;
                height: 30px;
                flex: 0 0 30px;
                place-items: center;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 50%;
                background: rgba(255, 255, 255, 0.07);
                color: #fff;
                font-size: 0.9rem;
                cursor: pointer;
            }}
            .background-player-toggle {{
                width: 36px;
                height: 36px;
                flex-basis: 36px;
                border: 0;
                background: linear-gradient(110deg, #ed4772, #b45bd0);
                font-size: 1rem;
            }}
            .background-player-button:focus-visible {{
                outline: 2px solid #fff;
                outline-offset: 2px;
            }}
            .background-player-volume-label {{
                min-width: 2.2rem;
                color: #c5c6cf;
                font-size: 0.68rem;
                text-align: center;
            }}
            @media (max-width: 380px) {{
                .background-player {{
                    column-gap: 0.5rem;
                    padding: 0.5rem;
                }}
                .background-player-controls,
                .background-player-transport,
                .background-player-volume {{
                    gap: 0.25rem;
                }}
                .background-player-button {{
                    width: 28px;
                    height: 28px;
                    flex-basis: 28px;
                }}
                .background-player-toggle {{
                    width: 34px;
                    height: 34px;
                    flex-basis: 34px;
                }}
            }}
        </style>
        <div class="background-player">
            <img src="%%MUSICO_THUMB%%" alt="">
            <div class="background-player-meta">
                <strong class="background-player-title">%%MUSICO_TITLE%%</strong>
                <span class="background-player-artist">%%MUSICO_ARTIST%%</span>
                <span class="background-player-state" id="player-state">Connecting</span>
            </div>
            <div class="background-player-controls">
                <div class="background-player-transport">
                    <button class="background-player-button" id="player-previous"
                            type="button" aria-label="Previous track" title="Previous">⏮</button>
                    <button class="background-player-button background-player-toggle"
                            id="player-toggle" type="button" aria-label="Play song">▶</button>
                    <button class="background-player-button" id="player-next"
                            type="button" aria-label="Next track" title="Next">⏭</button>
                </div>
                <div class="background-player-volume">
                    <button class="background-player-button" id="volume-down"
                            type="button" aria-label="Decrease volume" title="Volume down">−</button>
                    <span class="background-player-volume-label" id="player-volume">--</span>
                    <button class="background-player-button" id="volume-up"
                            type="button" aria-label="Increase volume" title="Volume up">+</button>
                </div>
            </div>
        </div>
        <script>
            (() => {{
                const appWindow = window.parent;
                const desiredVideoId = %%MUSICO_VIDEO_ID%%;
                const bootstrapVideoId = %%MUSICO_BOOTSTRAP_ID%%;
                appWindow.__musicoDesiredVideoId = desiredVideoId;
                appWindow.__musicoDesiredAutoplay = %%MUSICO_AUTOPLAY%%;
                if (typeof appWindow.__musicoLoadedVideoId === "undefined") {{
                    appWindow.__musicoLoadedVideoId = bootstrapVideoId;
                }}
                function findPlayerIframe() {{
                    const playerContainer = appWindow.document.querySelector(
                        '[class*="st-key-player_video"]'
                    );
                    const frames = playerContainer
                        ? Array.from(playerContainer.querySelectorAll("iframe"))
                        : [];
                    const youtubeFrame = frames.find((frame) =>
                        frame.src.includes("/embed/")
                    );
                    if (youtubeFrame) {{
                        return youtubeFrame;
                    }}
                    if (frames.length) {{
                        return frames[0];
                    }}
                    return appWindow.document.querySelector(
                        'iframe[src*="youtube.com/embed/"], iframe[src*="youtube-nocookie.com/embed/"]'
                    );
                }}
                const toggleButton = document.getElementById("player-toggle");
                const stateLabel = document.getElementById("player-state");
                const volumeLabel = document.getElementById("player-volume");
                const previousButton = document.getElementById("player-previous");
                const nextButton = document.getElementById("player-next");
                const volumeDownButton = document.getElementById("volume-down");
                const volumeUpButton = document.getElementById("volume-up");

                function readPlaybackState() {{
                    const player = appWindow.__musicoYouTubePlayer;
                    if (
                        appWindow.__musicoYouTubePlayerReady
                        && player
                        && typeof player.getPlayerState === "function"
                    ) {{
                        appWindow.__musicoYouTubePlaybackState =
                            player.getPlayerState();
                    }}
                    return appWindow.__musicoYouTubePlaybackState;
                }}

                function renderState() {{
                    const player = appWindow.__musicoYouTubePlayer;
                    const requestedState =
                        appWindow.__musicoYouTubeRequestedPlaybackState;
                    const playbackState = requestedState === null
                        || typeof requestedState === "undefined"
                        ? readPlaybackState()
                        : requestedState;
                    const playing = playbackState === 1 || playbackState === 3;
                    toggleButton.textContent = playing ? "Ⅱ" : "▶";
                    toggleButton.setAttribute(
                        "aria-label",
                        playing ? "Pause song" : "Play song"
                    );
                    stateLabel.textContent = !appWindow.__musicoYouTubePlayerReady
                        ? (appWindow.__musicoYouTubeApiFailed ? "Controls unavailable" : "Connecting")
                        : (playbackState === 3 ? "Buffering" : (playing ? "Playing" : "Paused"));
                    if (
                        appWindow.__musicoYouTubePlayerReady
                        && player
                        && typeof player.getVolume === "function"
                    ) {{
                        volumeLabel.textContent = `${{Math.round(player.getVolume())}}%`;
                    }} else if (typeof appWindow.__musicoYouTubeVolume === "number") {{
                        volumeLabel.textContent = `${{appWindow.__musicoYouTubeVolume}}%`;
                    }} else {{
                        volumeLabel.textContent = "--";
                    }}
                }}

                function bindPlayer() {{
                    const iframe = findPlayerIframe();
                    if (!iframe || !appWindow.YT || !appWindow.YT.Player) {{
                        return false;
                    }}
                    if (
                        appWindow.__musicoYouTubeFrame === iframe
                        && appWindow.__musicoYouTubePlayer
                    ) {{
                        appWindow.__musicoSyncPlayerTrack?.();
                        return true;
                    }}

                    appWindow.__musicoYouTubeFrame = iframe;
                    appWindow.__musicoYouTubePlayerReady = false;
                    appWindow.__musicoYouTubePlaybackState = -1;
                    appWindow.__musicoLoadedVideoId = bootstrapVideoId;
                    appWindow.__musicoYouTubeRequestedPlaybackState = null;
                    appWindow.__musicoPlaybackRequestToken =
                        (appWindow.__musicoPlaybackRequestToken || 0) + 1;
                    appWindow.__musicoYouTubePlayer = new appWindow.YT.Player(iframe, {{
                        playerVars: {{origin: appWindow.location.origin}},
                        events: {{
                            onReady(event) {{
                                if (appWindow.__musicoYouTubeFrame !== iframe) {{
                                    return;
                                }}
                                appWindow.__musicoYouTubePlayerReady = true;
                                appWindow.__musicoYouTubeRequestedPlaybackState = null;
                                appWindow.__musicoYouTubePlaybackState =
                                    event.target.getPlayerState();
                                appWindow.__musicoSyncPlayerTrack?.();
                                appWindow.__musicoRenderBackgroundPlayerState?.();
                            }},
                            onStateChange(event) {{
                                if (appWindow.__musicoYouTubeFrame !== iframe) {{
                                    return;
                                }}
                                appWindow.__musicoYouTubePlaybackState = event.data;
                                if (
                                    appWindow.__musicoYouTubeRequestedPlaybackState
                                    === event.data
                                ) {{
                                    appWindow.__musicoYouTubeRequestedPlaybackState = null;
                                    appWindow.__musicoPlaybackRequestToken =
                                        (appWindow.__musicoPlaybackRequestToken || 0) + 1;
                                }}
                                appWindow.__musicoRenderBackgroundPlayerState?.();
                            }}
                        }}
                    }});
                    return true;
                }}

                function observePlayer() {{
                    if (appWindow.__musicoYouTubeObserver) {{
                        return;
                    }}
                    const observer = new appWindow.MutationObserver(() => {{
                        bindPlayer();
                    }});
                    observer.observe(appWindow.document.body, {{
                        childList: true,
                        subtree: true
                    }});
                    appWindow.__musicoYouTubeObserver = observer;
                }}

                appWindow.__musicoSyncPlayerTrack = () => {{
                    const player = appWindow.__musicoYouTubePlayer;
                    const videoId = appWindow.__musicoDesiredVideoId;
                    if (
                        !appWindow.__musicoYouTubePlayerReady
                        || !player
                        || !videoId
                        || videoId === appWindow.__musicoLoadedVideoId
                    ) {{
                        return;
                    }}
                    if (appWindow.__musicoDesiredAutoplay) {{
                        if (typeof player.loadVideoById !== "function") {{
                            return;
                        }}
                        player.loadVideoById(videoId);
                    }} else {{
                        if (typeof player.cueVideoById !== "function") {{
                            return;
                        }}
                        player.cueVideoById(videoId);
                    }}
                    appWindow.__musicoYouTubeRequestedPlaybackState = null;
                    appWindow.__musicoPlaybackRequestToken =
                        (appWindow.__musicoPlaybackRequestToken || 0) + 1;
                    appWindow.__musicoLoadedVideoId = videoId;
                    appWindow.__musicoYouTubePlaybackState =
                        appWindow.__musicoDesiredAutoplay ? 3 : 5;
                }};
                appWindow.__musicoRenderBackgroundPlayerState = renderState;

                function loadPlayerApi() {{
                    if (appWindow.YT && appWindow.YT.Player) {{
                        bindPlayer();
                        return;
                    }}
                    if (appWindow.__musicoYouTubeApiLoading) {{
                        return;
                    }}
                    appWindow.__musicoYouTubeApiLoading = true;
                    const previousReady = appWindow.onYouTubeIframeAPIReady;
                    appWindow.onYouTubeIframeAPIReady = () => {{
                        if (typeof previousReady === "function") {{
                            previousReady();
                        }}
                        appWindow.__musicoYouTubeApiLoading = false;
                        bindPlayer();
                    }};
                    const script = appWindow.document.createElement("script");
                    script.src = "https://www.youtube.com/iframe_api";
                    script.onerror = () => {{
                        appWindow.__musicoYouTubeApiLoading = false;
                        appWindow.__musicoYouTubeApiFailed = true;
                        renderState();
                    }};
                    appWindow.document.head.appendChild(script);
                }}

                toggleButton.addEventListener("click", () => {{
                    if (appWindow.YT && appWindow.YT.Player) {{
                        bindPlayer();
                    }}
                    const player = appWindow.__musicoYouTubePlayer;
                    const playbackState =
                        appWindow.__musicoYouTubeRequestedPlaybackState
                        ?? readPlaybackState();
                    const playing = playbackState === 1 || playbackState === 3;
                    const command = playing ? "pauseVideo" : "playVideo";
                    const requestedState = playing ? 2 : 1;
                    const requestToken =
                        (appWindow.__musicoPlaybackRequestToken || 0) + 1;
                    appWindow.__musicoPlaybackRequestToken = requestToken;
                    appWindow.__musicoYouTubeRequestedPlaybackState =
                        requestedState;
                    if (player && typeof player[command] === "function") {{
                        if (!playing && playbackState === 0 && typeof player.seekTo === "function") {{
                            player.seekTo(0, true);
                        }}
                        player[command]();
                    }} else {{
                        const iframe = findPlayerIframe();
                        iframe?.contentWindow?.postMessage(
                            JSON.stringify({{
                                event: "command",
                                func: command,
                                args: []
                            }}),
                            "https://www.youtube.com"
                        );
                    }}
                    appWindow.__musicoYouTubePlaybackState = requestedState;
                    window.setTimeout(() => {{
                        if (appWindow.__musicoPlaybackRequestToken !== requestToken) {{
                            return;
                        }}
                        appWindow.__musicoYouTubeRequestedPlaybackState = null;
                        readPlaybackState();
                        appWindow.__musicoRenderBackgroundPlayerState?.();
                    }}, 1500);
                    renderState();
                }});

                function triggerStreamlitAction(key) {{
                    const button = appWindow.document.querySelector(
                        `[class*="st-key-${{key}}"] button`
                    );
                    if (button) {{
                        button.click();
                    }} else {{
                        stateLabel.textContent = "Controls unavailable";
                    }}
                }}

                function changeVolume(amount) {{
                    if (appWindow.YT && appWindow.YT.Player) {{
                        bindPlayer();
                    }}
                    const player = appWindow.__musicoYouTubePlayer;
                    const currentVolume = (
                        appWindow.__musicoYouTubePlayerReady
                        && player
                        && typeof player.getVolume === "function"
                    )
                        ? player.getVolume()
                        : (appWindow.__musicoYouTubeVolume ?? 100);
                    const volume = Math.max(0, Math.min(100, currentVolume + amount));
                    appWindow.__musicoYouTubeVolume = volume;
                    if (
                        appWindow.__musicoYouTubePlayerReady
                        && player
                        && typeof player.setVolume === "function"
                    ) {{
                        player.setVolume(volume);
                    }} else {{
                        const iframe = findPlayerIframe();
                        iframe?.contentWindow?.postMessage(
                            JSON.stringify({{
                                event: "command",
                                func: "setVolume",
                                args: [volume]
                            }}),
                            "https://www.youtube.com"
                        );
                    }}
                    renderState();
                }}

                previousButton.addEventListener(
                    "click",
                    () => triggerStreamlitAction("background_previous")
                );
                nextButton.addEventListener(
                    "click",
                    () => triggerStreamlitAction("background_next")
                );
                volumeDownButton.addEventListener("click", () => changeVolume(-10));
                volumeUpButton.addEventListener("click", () => changeVolume(10));

                loadPlayerApi();
                observePlayer();
                renderState();
                window.setInterval(renderState, 400);
            }})();
        </script>
    """
    controls_html = (
        controls_html.replace("%%MUSICO_THUMB%%", thumbnail)
        .replace("%%MUSICO_TITLE%%", title)
        .replace("%%MUSICO_ARTIST%%", artist)
        .replace("%%MUSICO_VIDEO_ID%%", json.dumps(str(track.get("videoId", ""))))
        .replace("%%MUSICO_BOOTSTRAP_ID%%", json.dumps(str(bootstrap_video_id)))
        .replace("%%MUSICO_AUTOPLAY%%", "true" if autoplay else "false")
    )
    with st.container(key="background_player_controls"):
        st.components.v1.html(controls_html, height=120, scrolling=False)
    with st.container(key="background_player_actions"):
        st.button(
            "Previous background track",
            key="background_previous",
            on_click=actions.play_background_previous,
        )
        st.button(
            "Next background track",
            key="background_next",
            on_click=actions.play_background_next,
        )


def render(actions, visible=True):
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
    if (
        not st.session_state.results
        and visible
        and not st.session_state.get("persistent_player_track")
    ):
        st.info("No tracks found for that search. Try another query.")
        st.markdown('<div class="player-page-visible-marker"></div>', unsafe_allow_html=True)
    else:
        if visible:
            selected = (
                st.session_state.selected_track
                or st.session_state.get("persistent_player_track")
                or st.session_state.results[0]
            )
        else:
            selected = st.session_state.get("persistent_player_track")
            if not selected:
                return
        bootstrap_video_id = st.session_state.setdefault(
            "player_iframe_bootstrap_video_id",
            selected["videoId"],
        )
        st.markdown('<div id="now-playing-anchor"></div>', unsafe_allow_html=True)
        scroll_to_now_playing = (
            visible and st.session_state.pop("scroll_to_now_playing", False)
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
            if visible:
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

            if visible:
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
                            playlist_id for playlist_id in playlist_labels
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
                    f"https://www.youtube.com/embed/{bootstrap_video_id}?playsinline=1&controls=1&rel=0&enablejsapi=1",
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
            if visible and st.session_state.get("last_history_video_id") != selected.get("videoId"):
                if record_play(selected):
                    st.session_state.last_history_video_id = selected.get("videoId")
            if scroll_to_now_playing:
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
            if visible:
                st.markdown('<div class="player-page-visible-marker"></div>', unsafe_allow_html=True)
            _render_background_player_controls(
                selected,
                bootstrap_video_id,
                st.session_state.get("background_player_autoplay_track_id")
                == selected.get("videoId"),
                actions,
            )
            if not visible:
                return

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
                        st.session_state.selected_track = {
                            **track,
                            "item_type": "track",
                        }
                        st.session_state.background_player_autoplay_track_id = track[
                            "videoId"
                        ]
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
