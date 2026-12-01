
from html import escape

import streamlit as st


def render(actions):
    results = st.session_state.results
    st.button("← Back to Discover", key="catalog_back", on_click=actions.return_to_home)
    if not results:
        st.info("No results matched those filters. Try another query or language.")
        return

    st.markdown('<div class="section-heading"><span>SEARCH RESULTS</span></div>', unsafe_allow_html=True)
    with st.container(key="catalog_results_grid"):
        columns = st.columns(4)
        for index, item in enumerate(results):
            with columns[index % 4]:
                st.markdown(
                    f"""
                    <div class="track-card">
                        <img src="{escape(item.get('thumb', ''), quote=True)}" alt="">
                        <strong>{escape(item.get('title', 'Unknown')[:42])}</strong>
                        <span>{escape(item.get('artist', item.get('item_type', '').title())[:40])}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                item_type = item.get("item_type")
                if item_type == "artist":
                    st.button(
                        "Explore artist",
                        key=f"catalog_artist_{index}_{item.get('browse_id', '')}",
                        disabled=not item.get("browse_id"),
                        use_container_width=True,
                        on_click=actions.open_artist,
                        args=(item.get("browse_id", ""), item.get("title", "")),
                    )
                elif item_type == "album":
                    st.button(
                        "Open album",
                        key=f"catalog_album_{index}_{item.get('browse_id', '')}",
                        disabled=not item.get("browse_id"),
                        use_container_width=True,
                        on_click=actions.open_album,
                        args=(item.get("browse_id", ""), item.get("title", "")),
                    )
                else:
                    play_col, queue_col = st.columns(2)
                    with play_col:
                        st.button(
                            "Listen",
                            key=f"catalog_play_{index}_{item.get('videoId', '')}",
                            use_container_width=True,
                            on_click=actions.play_track,
                            args=(item,),
                        )
                    with queue_col:
                        st.button(
                            "＋ Queue",
                            key=f"catalog_queue_{index}_{item.get('videoId', '')}",
                            use_container_width=True,
                            on_click=actions.enqueue_track,
                            args=(item,),
                        )
