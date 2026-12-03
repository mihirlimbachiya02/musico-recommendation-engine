from html import escape

import streamlit as st

from backend.components.track_card_click import render_track_card_click_bridge
from backend.features import TRACK_TAG_OPTIONS, sort_tracks


def _set_library_track_action(video_id, action):
    current_key = f"library_track_action_{video_id}"
    for key in list(st.session_state.keys()):
        if key.startswith("library_track_action_") and key != current_key:
            st.session_state[key] = None
    st.session_state[current_key] = action


def _render_dismiss_library_track_action(video_id):
    st.button(
        "Dismiss actions",
        key=f"library_page_dismiss_{video_id}",
        on_click=_set_library_track_action,
        args=(video_id, None),
    )


def _toggle_library_track_tag(video_id, tag, initial_tags, save_tags):
    key = f"library_track_tag_selection_{video_id}"
    selected_tags = st.session_state.setdefault(key, list(initial_tags))
    previous_tags = selected_tags.copy()
    if tag not in selected_tags and len(selected_tags) >= 8:
        st.warning("A track can have up to 8 tags.")
        return
    if tag in selected_tags:
        selected_tags.remove(tag)
    else:
        selected_tags.append(tag)
    if save_tags(video_id, selected_tags.copy()):
        st.toast(f"{'Added tag' if tag in selected_tags else 'Removed tag'}: {tag}")
    else:
        st.session_state[key] = previous_tags


def render(actions):
    render_track_card_click_bridge()

    get_saved_tracks = actions.get_saved_tracks
    get_playlists = actions.get_playlists
    playlist_col = actions.playlist_col
    remove_track = actions.remove_track
    add_tracks_to_playlists = actions.add_tracks_to_playlists
    clear_library = actions.clear_library
    create_playlist = actions.create_playlist
    open_playlist = actions.open_playlist
    update_playlist = actions.update_playlist
    delete_playlist = actions.delete_playlist
    set_track_tags = actions.set_track_tags

    all_saved_songs = get_saved_tracks()
    playlists = get_playlists()
    available_tags = list(TRACK_TAG_OPTIONS)
    for song in all_saved_songs:
        tags = song.get("tags", [])
        if isinstance(tags, list):
            available_tags.extend(
                tag for tag in tags
                if isinstance(tag, str) and tag not in available_tags
            )
    st.markdown(
        f"""
        <section class="library-hero">
            <div class="library-hero-copy">
                <span class="eyebrow">YOUR COLLECTION</span>
                <h1>Your Library</h1>
                <p>Your saved songs and playlists, together in one place.</p>
            </div>
            <div class="library-stats">
                <div><strong>{len(all_saved_songs)}</strong><span>Saved tracks</span></div>
                <div><strong>{len(playlists)}</strong><span>Playlists</span></div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="library_toolbar"):
        sort_col, tag_col = st.columns([1, 1], gap="medium")
        with sort_col:
            sort_by = st.selectbox(
                "Sort saved songs",
                ("Recently added", "Title", "Artist"),
                key="library_track_sort",
            )
        with tag_col:
            selected_tags = st.multiselect(
                "Filter by tags",
                available_tags,
                key="library_tag_filter",
                placeholder="All tags",
            )
    saved_songs = sort_tracks(all_saved_songs, sort_by)
    if selected_tags:
        saved_songs = [
            song for song in saved_songs
            if isinstance(song.get("tags", []), list)
            and any(tag in song.get("tags", []) for tag in selected_tags)
        ]

    st.markdown(
        f'<div class="section-heading library-section-heading"><span>SAVED TRACKS</span>'
        f'<small>{len(saved_songs)} {"track" if len(saved_songs) == 1 else "tracks"}</small></div>',
        unsafe_allow_html=True,
    )
    if not saved_songs:
        if all_saved_songs and selected_tags:
            st.info("No saved tracks match those tags. Adjust or clear the tag filter above.")
        else:
            st.markdown(
                """
                <div class="library-empty">
                    <div class="library-empty-icon">♪</div>
                    <div><strong>Your saved songs will show up here</strong>
                    <span>Save a track from its player to keep it close.</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        if playlist_col is None or st.session_state.mongo_unavailable:
            st.caption("Saved on this device")
        with st.container(key="library_saved_tracks_list"):
            for index, song in enumerate(saved_songs):
                add_playlist_key = f"library_{song['videoId']}"
                with st.container(key=f"library_track_row_{index}_{song['videoId']}"):
                    play_key = f"library_page_play_{index}_{song['videoId']}"
                    track_col, actions_col = st.columns([7.7, 2.3], gap="small")
                    with track_col:
                        existing_tags = song.get("tags", [])
                        if not isinstance(existing_tags, list):
                            existing_tags = []
                        existing_tags = [
                            tag for tag in existing_tags
                            if isinstance(tag, str)
                        ]
                        tag_options = list(TRACK_TAG_OPTIONS)
                        tag_options.extend(
                            tag for tag in existing_tags
                            if tag not in tag_options
                        )
                        st.markdown(
                            f"""
                            <div class="library-track-info" role="button" tabindex="0"
                                 aria-label="Play {escape(song.get('title', 'Unknown track'), quote=True)}"
                                 data-musico-play-button-key="{escape(play_key, quote=True)}">
                                <img src="{escape(song.get('thumb', ''), quote=True)}" alt="">
                                <div class="library-track-copy">
                                    <strong>{escape(song.get('title', 'Unknown track'))}</strong>
                                    <span>{escape(song.get('artist', 'Unknown Artist'))}</span>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with actions_col:
                        with st.container(key=f"library_track_actions_{song['videoId']}"):
                            play_col, menu_col, remove_col = st.columns(3, gap="small")
                            with play_col:
                                if st.button(
                                    "▶",
                                    key=play_key,
                                    help=f"Play {song.get('title', 'track')}",
                                    use_container_width=True,
                                ):
                                    actions.play_track(song)
                                    st.rerun()
                            with menu_col:
                                action_key = f"library_track_action_{song['videoId']}"
                                is_menu_open = st.session_state.get(action_key) is not None
                                st.button(
                                    "⋮",
                                    key=f"library_page_more_{song['videoId']}",
                                    help=f"Track options for {song.get('title', 'this track')}",
                                    use_container_width=True,
                                    on_click=_set_library_track_action,
                                    args=(
                                        song["videoId"],
                                        None if is_menu_open else "menu",
                                    ),
                                )
                            with remove_col:
                                if st.button(
                                    "×",
                                    key=f"library_page_remove_{index}_{song['videoId']}",
                                    help=f"Remove {song.get('title', 'track')} from your library",
                                    use_container_width=True,
                                ):
                                    if remove_track(song["videoId"]):
                                        st.rerun()
                    action_key = f"library_track_action_{song['videoId']}"
                    selected_action = st.session_state.get(action_key)
                    if selected_action == "menu":
                        with st.container(key=f"library_track_menu_{song['videoId']}"):
                            _render_dismiss_library_track_action(song["videoId"])
                            if st.button(
                                "＋  Add to queue",
                                key=f"library_page_queue_{song['videoId']}",
                                use_container_width=True,
                            ):
                                actions.enqueue_track(song)
                                st.session_state[action_key] = None
                                st.rerun()
                            st.button(
                                "▤  Add to playlists",
                                key=f"library_page_open_playlists_{song['videoId']}",
                                use_container_width=True,
                                disabled=not playlists,
                                on_click=_set_library_track_action,
                                args=(song["videoId"], "playlists"),
                            )
                            st.button(
                                "✎  Edit tags",
                                key=f"library_page_open_tags_{song['videoId']}",
                                use_container_width=True,
                                on_click=_set_library_track_action,
                                args=(song["videoId"], "tags"),
                            )
                    elif selected_action == "playlists":
                        with st.container(key=f"library_track_menu_{song['videoId']}"):
                            _render_dismiss_library_track_action(song["videoId"])
                            actions.render_track_playlist_add_panel(
                                song,
                                add_playlist_key,
                                playlists,
                                add_tracks_to_playlists,
                                force_open=True,
                                compact=True,
                                remove_track_from_playlist=actions.remove_track_from_playlist,
                            )
                    elif selected_action == "tags":
                        tag_selection_key = f"library_track_tag_selection_{song['videoId']}"
                        st.session_state.setdefault(tag_selection_key, existing_tags.copy())
                        with st.container(key=f"library_track_menu_{song['videoId']}"):
                            _render_dismiss_library_track_action(song["videoId"])
                            with st.container(key=f"library_track_action_options_{song['videoId']}"):
                                for tag_index, tag in enumerate(tag_options):
                                    selected = tag in st.session_state[tag_selection_key]
                                    st.button(
                                        f"{'☑' if selected else '☐'}  {tag}",
                                        key=f"library_tag_option_{song['videoId']}_{tag_index}",
                                        use_container_width=True,
                                        on_click=_toggle_library_track_tag,
                                        args=(
                                            song["videoId"],
                                            tag,
                                            existing_tags,
                                            set_track_tags,
                                        ),
                                    )
        if st.button("Clear saved tracks", key="library_page_clear"):
            st.session_state.confirm_clear_library = True
            st.rerun()
        if st.session_state.get("confirm_clear_library"):
            with st.container(key="library_clear_confirmation"):
                st.markdown(
                    "<strong>Remove all saved tracks?</strong>"
                    "<span>Your playlists will not be affected.</span>",
                    unsafe_allow_html=True,
                )
                confirm_col, cancel_col = st.columns(2, gap="small")
                with confirm_col:
                    if st.button(
                        "Remove all saved tracks",
                        key="library_confirm_clear",
                        type="primary",
                        use_container_width=True,
                    ):
                        if clear_library():
                            st.session_state.confirm_clear_library = False
                            st.rerun()
                with cancel_col:
                    if st.button(
                        "Cancel",
                        key="library_cancel_clear",
                        use_container_width=True,
                    ):
                        st.session_state.confirm_clear_library = False
                        st.rerun()

    st.markdown(
        f'<div class="section-heading library-section-heading"><span>PLAYLISTS</span>'
        f'<small>{len(playlists)} {"playlist" if len(playlists) == 1 else "playlists"}</small></div>',
        unsafe_allow_html=True,
    )
    with st.container(key="library_playlist_controls"):
        if playlists:
            create_area, sort_area = st.columns([1.5, 1], gap="medium")
        else:
            create_area = st.container()
            sort_area = None

        with create_area:
            with st.container(key="library_create_playlist"):
                if not st.session_state.show_create_playlist_form:
                    if st.button(
                        "＋  Create playlist",
                        key="open_create_playlist",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state.show_create_playlist_form = True
                        st.rerun()
                else:
                    with st.form("create_playlist_form", clear_on_submit=False):
                        playlist_name = st.text_input(
                            "Playlist name",
                            placeholder="e.g. Weekend favorites",
                            label_visibility="collapsed",
                            key="playlist_name_input",
                        )
                        create_col, cancel_col = st.columns(2, gap="small")
                        with create_col:
                            create_submitted = st.form_submit_button(
                                "Create",
                                type="primary",
                                use_container_width=True,
                            )
                        with cancel_col:
                            cancel_create = st.form_submit_button(
                                "Cancel",
                                use_container_width=True,
                            )
                    if create_submitted and create_playlist(playlist_name):
                        st.session_state.show_create_playlist_form = False
                        st.rerun()
                    elif cancel_create:
                        st.session_state.show_create_playlist_form = False
                        st.rerun()

        if playlists:
            with sort_area:
                playlist_sort = st.selectbox(
                    "Sort playlists",
                    ("Name", "Most tracks"),
                    key="library_playlist_sort",
                )

    if not playlists:
        st.markdown(
            """
            <div class="library-empty playlist-empty">
                <div>
                    <span class="welcome-kicker">MAKE IT YOURS</span>
                    <strong>Create a playlist for every mood</strong>
                    <span>Give your favorite songs a place to live.</span>
                </div>
                <div class="library-empty-icon">♫</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        playlists = sorted(
            playlists,
            key=(
                (lambda item: len(item.get("tracks", [])))
                if playlist_sort == "Most tracks"
                else (lambda item: item.get("name", "").casefold())
            ),
            reverse=playlist_sort == "Most tracks",
        )
        playlist_columns = st.columns(3)
        for index, item in enumerate(playlists):
            tracks = item.get("tracks", [])
            playlist_id = item["playlist_id"]
            playlist_name = item.get("name", "Untitled playlist")
            with playlist_columns[index % 3]:
                with st.container(key=f"library_playlist_card_{playlist_id}"):
                    st.markdown(
                        f"""
                        <div class="library-playlist-art"><span>♫</span></div>
                        <div class="library-playlist-copy">
                            <strong>{escape(playlist_name)}</strong>
                            <span>{len(tracks)} {'song' if len(tracks) == 1 else 'songs'}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.container(key=f"library_playlist_actions_{playlist_id}"):
                        st.button(
                            "Open playlist  →",
                            key=f"open_playlist_{playlist_id}",
                            on_click=open_playlist,
                            args=(playlist_id,),
                            use_container_width=True,
                        )
                        with st.container(key=f"library_playlist_icon_actions_{playlist_id}"):
                            edit_col, delete_col = st.columns(2, gap="small")
                            with edit_col:
                                if st.button(
                                    "✎",
                                    key=f"edit_playlist_{playlist_id}",
                                    help=f"Rename {item.get('name', 'playlist')}",
                                    use_container_width=True,
                                ):
                                    st.session_state.editing_playlist_id = playlist_id
                                    st.session_state.delete_playlist_confirm = None
                                    st.rerun()
                            with delete_col:
                                if st.button(
                                    "🗑",
                                    key=f"delete_playlist_{playlist_id}",
                                    help=f"Delete {item.get('name', 'playlist')}",
                                    use_container_width=True,
                                ):
                                    st.session_state.delete_playlist_confirm = playlist_id
                                    st.session_state.editing_playlist_id = None
                                    st.rerun()

                    if st.session_state.editing_playlist_id == playlist_id:
                        with st.container(key=f"library_playlist_edit_{playlist_id}"):
                            with st.form(f"library_rename_playlist_{playlist_id}"):
                                st.markdown(
                                    '<div class="playlist-edit-label">RENAME PLAYLIST</div>',
                                    unsafe_allow_html=True,
                                )
                                renamed = st.text_input(
                                    "Playlist name",
                                    value=item.get("name", ""),
                                    key=f"library_rename_name_{playlist_id}",
                                    label_visibility="collapsed",
                                )
                                save_col, cancel_col = st.columns(2, gap="small")
                                with save_col:
                                    rename_submitted = st.form_submit_button(
                                        "Save",
                                        key=f"library_save_rename_{playlist_id}",
                                        type="primary",
                                        use_container_width=True,
                                    )
                                with cancel_col:
                                    cancel_edit = st.form_submit_button(
                                        "Cancel",
                                        key=f"edit_cancel_{playlist_id}",
                                        type="secondary",
                                        use_container_width=True,
                                    )
                        if rename_submitted:
                            if update_playlist(playlist_id, name=renamed):
                                st.session_state.editing_playlist_id = None
                                st.toast("Playlist renamed")
                                st.rerun()
                        elif cancel_edit:
                            st.session_state.editing_playlist_id = None
                            st.rerun()

                    if st.session_state.delete_playlist_confirm == playlist_id:
                        with st.container(key=f"library_playlist_delete_confirm_{playlist_id}"):
                            st.markdown(
                                f'<div class="playlist-delete-label">Delete '
                                f'<strong>{escape(playlist_name)}</strong>?</div>',
                                unsafe_allow_html=True,
                            )
                            confirm_col, cancel_col = st.columns(2, gap="small")
                            with confirm_col:
                                if st.button(
                                    "Delete",
                                    key=f"library_confirm_delete_{playlist_id}",
                                    use_container_width=True,
                                ):
                                    if delete_playlist(playlist_id):
                                        st.session_state.delete_playlist_confirm = None
                                        st.session_state.editing_playlist_id = None
                                        st.rerun()
                            with cancel_col:
                                if st.button(
                                    "Cancel",
                                    key=f"library_cancel_delete_{playlist_id}",
                                    use_container_width=True,
                                ):
                                    st.session_state.delete_playlist_confirm = None
                                    st.rerun()
