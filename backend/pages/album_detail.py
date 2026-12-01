"""Render album information and its playable track list."""

from html import escape

import streamlit as st


def render(actions):
    album_id = st.session_state.get("selected_album_id")
    if not album_id:
        st.info("Choose an album from search results to explore its tracks.")
        if st.button("Back to Discover", key="album_back_home"):
            actions.return_to_home()
            st.rerun()
        return

    try:
        album = actions.get_album_details(album_id)
    except Exception:
        st.error("We couldn't load this album right now. Please try again.")
        return

    st.button("← Back to Discover", key="album_back", on_click=actions.return_to_home)
    st.markdown(
        f"""
        <div class="playlist-detail-header">
            <img class="playlist-cover large" src="{escape(album.get('thumb', ''), quote=True)}" alt="">
            <div>
                <span class="eyebrow">ALBUM</span>
                <h1>{escape(album.get('title', 'Unknown Album'))}</h1>
                <p>{escape(album.get('artist', 'Unknown Artist'))} · {len(album.get('tracks', []))} tracks</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    tracks = album.get("tracks", [])
    if not tracks:
        st.info("No tracks were returned for this album.")
        return
    for index, track in enumerate(tracks):
        track_col, play_col, queue_col = st.columns([7, 1.5, 1.5], gap="small")
        with track_col:
            st.markdown(
                f"""
                <div class="playlist-track">
                    <img src="{escape(track.get('thumb', ''), quote=True)}" alt="">
                    <div><strong>{escape(track.get('title', 'Unknown Track'))}</strong>
                    <span>{escape(track.get('artist', album.get('artist', 'Unknown Artist')))}</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with play_col:
            st.button(
                "Listen",
                key=f"album_play_{index}_{track['videoId']}",
                use_container_width=True,
                on_click=actions.play_track,
                args=(track,),
            )
        with queue_col:
            st.button(
                "＋ Queue",
                key=f"album_queue_{index}_{track['videoId']}",
                use_container_width=True,
                on_click=actions.enqueue_track,
                args=(track,),
            )
