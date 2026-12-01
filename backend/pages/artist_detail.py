
from html import escape

import streamlit as st


def render(actions):
    artist_id = st.session_state.get("selected_artist_id")
    if not artist_id:
        st.info("Choose an artist from search results to explore their music.")
        if st.button("Back to Home", key="artist_back_home"):
            actions.return_to_home()
            st.rerun()
        return

    try:
        artist = actions.get_artist_details(artist_id)
    except Exception:
        st.error("We couldn't load this artist right now. Please try again.")
        return

    st.button("← Back to Discover", key="artist_back", on_click=actions.return_to_home)
    thumb = escape(artist.get("thumb", ""), quote=True)
    name = escape(artist.get("name", "Unknown Artist"))
    description = escape(artist.get("description", "")[:320])
    st.markdown(
        f"""
        <section class="library-hero">
            <div class="library-hero-copy">
                <span class="eyebrow">ARTIST</span>
                <h1>{name}</h1>
                <p>{description or "Explore popular tracks and albums by this artist."}</p>
            </div>
            <img class="artist-hero-image" src="{thumb}" alt="">
        </section>
        """,
        unsafe_allow_html=True,
    )

    albums = artist.get("albums", [])
    if albums:
        st.markdown('<div class="section-heading"><span>ALBUMS</span></div>', unsafe_allow_html=True)
        album_columns = st.columns(4)
        for index, album in enumerate(albums[:12]):
            with album_columns[index % 4]:
                st.markdown(
                    f"""
                    <div class="track-card">
                        <img src="{escape(album.get('thumb', ''), quote=True)}" alt="">
                        <strong>{escape(album.get('title', 'Unknown Album')[:42])}</strong>
                        <span>{escape(album.get('artist', name)[:40])}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.button(
                    "Open album",
                    key=f"artist_album_{album.get('browse_id', index)}",
                    disabled=not album.get("browse_id"),
                    use_container_width=True,
                    on_click=actions.open_album,
                    args=(album.get("browse_id", ""), album.get("title", "")),
                )

    tracks = artist.get("tracks", [])
    st.markdown('<div class="section-heading"><span>POPULAR TRACKS</span></div>', unsafe_allow_html=True)
    if not tracks:
        st.info("No popular tracks were returned for this artist.")
        return
    columns = st.columns(4)
    for index, track in enumerate(tracks[:20]):
        with columns[index % 4]:
            st.markdown(
                f"""
                <div class="track-card">
                    <img src="{escape(track.get('thumb', ''), quote=True)}" alt="">
                    <strong>{escape(track.get('title', 'Unknown Track')[:42])}</strong>
                    <span>{escape(track.get('artist', name)[:40])}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            play_col, queue_col = st.columns(2)
            with play_col:
                st.button(
                    "Listen",
                    key=f"artist_play_{track['videoId']}",
                    use_container_width=True,
                    on_click=actions.play_track,
                    args=(track,),
                )
            with queue_col:
                st.button(
                    "＋ Queue",
                    key=f"artist_queue_{track['videoId']}",
                    use_container_width=True,
                    on_click=actions.enqueue_track,
                    args=(track,),
                )
