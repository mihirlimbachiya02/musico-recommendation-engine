
from html import escape
import random

import streamlit as st

from backend.components.track_card_click import render_track_card_click_bridge


def _render_horizontal_carousel_controls(
    carousel_key,
    list_key,
    item_key_prefix,
    label_prefix,
):
    for direction, side, icon in (
        (-1, "previous", "‹"),
        (1, "next", "›"),
    ):
        with st.container(key=f"{carousel_key}_{side}"):
            st.components.v1.html(
                f"""
                <style>
                    html, body {{ margin: 0; padding: 0; overflow: hidden; }}
                    button {{
                        width: 32px;
                        height: 32px;
                        padding: 0;
                        border: 1px solid rgba(255, 255, 255, 0.14);
                        border-radius: 50%;
                        background: rgba(25, 26, 35, 0.96);
                        color: #f7f7fa;
                        font: 24px/1 "DM Sans", sans-serif;
                        cursor: pointer;
                        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.32);
                    }}
                    button:hover {{
                        border-color: rgba(239, 71, 111, 0.48);
                        background: rgba(239, 71, 111, 0.18);
                    }}
                    button[hidden] {{ display: none; }}
                </style>
                <button type="button" aria-label="{label_prefix} {side}"
                        title="{label_prefix} {side}">{icon}</button>
                <script>
                    const appWindow = window.parent;
                    const button = document.querySelector("button");
                    const direction = {direction};
                    let carousel = null;
                    const findByStreamlitKey = (key) => {{
                        const className = `st-key-${{key}}`;
                        return Array.from(
                            appWindow.document.querySelectorAll("[class]")
                        ).find((element) => element.classList.contains(className)) || null;
                    }};
                    function updateVisibility() {{
                        const wrapper = findByStreamlitKey("{carousel_key}_{side}");
                        const carouselWrapper = findByStreamlitKey("{carousel_key}");
                        if (carouselWrapper) carouselWrapper.style.position = "relative";
                        if (!carousel) {{
                            button.hidden = true;
                            if (wrapper) wrapper.style.display = "none";
                            return;
                        }}
                        const maxScroll = carousel.scrollWidth - carousel.clientWidth;
                        const canScroll = direction < 0
                            ? carousel.scrollLeft > 1
                            : carousel.scrollLeft < maxScroll - 1;
                        button.hidden = maxScroll <= 1 || !canScroll;
                        if (wrapper) wrapper.style.display = button.hidden ? "none" : "block";
                    }}
                    function connectCarousel() {{
                        carousel = findByStreamlitKey("{list_key}");
                        if (!carousel) return false;
                        carousel.addEventListener("scroll", updateVisibility, {{ passive: true }});
                        const resizeObserver = new ResizeObserver(updateVisibility);
                        resizeObserver.observe(carousel);
                        const carouselWrapper = findByStreamlitKey("{carousel_key}");
                        if (carouselWrapper) resizeObserver.observe(carouselWrapper);
                        requestAnimationFrame(updateVisibility);
                        return true;
                    }}
                    button.addEventListener("click", () => {{
                        if (!carousel) return;
                        const card = carousel.querySelector(
                            '[class*="st-key-{item_key_prefix}"]'
                        );
                        const item = card?.closest('[data-testid="stElementContainer"]')
                            || carousel.firstElementChild;
                        const itemWidth = item?.getBoundingClientRect().width
                            || carousel.clientWidth * 0.23;
                        const gap = parseFloat(getComputedStyle(carousel).columnGap) || 0;
                        carousel.scrollBy({{
                            left: direction * (itemWidth + gap) * 3,
                            behavior: "smooth"
                        }});
                    }});
                    if (!connectCarousel()) {{
                        const mutationObserver = new MutationObserver(() => {{
                            if (connectCarousel()) mutationObserver.disconnect();
                        }});
                        mutationObserver.observe(appWindow.document.documentElement, {{
                            childList: true,
                            subtree: true
                        }});
                    }}
                </script>
                """,
                height=36,
                width=36,
                scrolling=False,
            )


def render(actions):
    MUSIC_CATEGORIES = actions.MUSIC_CATEGORIES
    choose_quick_pick = actions.choose_quick_pick
    get_home_tracks = actions.get_home_tracks
    get_saved_tracks = actions.get_saved_tracks
    get_recently_played = actions.get_recently_played
    listen_to_track = actions.listen_to_track
    save_track_from_button = actions.save_track_from_button
    enqueue_track = actions.enqueue_track
    play_track = actions.play_track

    render_track_card_click_bridge()

    saved_tracks = get_saved_tracks()
    recent_tracks = get_recently_played(12)
    if saved_tracks or recent_tracks:
        with st.container(key="home_discovery_actions"):
            if saved_tracks:
                random_col, mix_col = st.columns(2, gap="medium")
                with random_col:
                    if st.button(
                        "🎲  Random track",
                        key="random_library_track",
                        use_container_width=True,
                    ):
                        play_track(random.choice(saved_tracks))
                        st.rerun()
            else:
                mix_col = st.container()
            with mix_col:
                if st.button(
                    "✨  Daily Mix",
                    key="build_daily_mix",
                    use_container_width=True,
                ):
                    try:
                        with st.spinner("Making a mix from your listening history..."):
                            st.session_state.daily_mix_tracks = actions.get_daily_mix(
                                saved_tracks,
                                recent_tracks,
                            )
                    except Exception as exc:
                        st.error(f"Your Daily Mix is temporarily unavailable: {exc}")

    st.markdown('<div class="section-heading"><span>QUICK PICKS</span></div>', unsafe_allow_html=True)
    quick_pick_items = []
    for start_index in range(0, len(MUSIC_CATEGORIES), 8):
        page_categories = MUSIC_CATEGORIES[start_index:start_index + 8]
        first_row = page_categories[:4]
        second_row = page_categories[4:8]
        for column_index, category in enumerate(first_row):
            quick_pick_items.append(category)
            if column_index < len(second_row):
                quick_pick_items.append(second_row[column_index])

    with st.container(key="quick_picks_carousel"):
        with st.container(key="quick_picks_list"):
            for label, query_value in quick_pick_items:
                st.button(
                    label,
                    key=f"quick_{label}",
                    use_container_width=True,
                    on_click=choose_quick_pick,
                    args=(query_value,),
                )
        for direction, label, icon in (
            (-1, "Show previous quick picks", "‹"),
            (1, "Show more quick picks", "›"),
        ):
            with st.container(key=f"quick_picks_{'previous' if direction < 0 else 'next'}"):
                st.components.v1.html(
                    f"""
                    <style>
                        html, body {{ margin: 0; padding: 0; overflow: hidden; }}
                        button {{
                            width: 32px;
                            height: 32px;
                            padding: 0;
                            border: 1px solid rgba(255, 255, 255, 0.14);
                            border-radius: 50%;
                            background: rgba(25, 26, 35, 0.96);
                            color: #f7f7fa;
                            font: 24px/1 "DM Sans", sans-serif;
                            cursor: pointer;
                            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.32);
                        }}
                        button:hover {{
                            border-color: rgba(239, 71, 111, 0.48);
                            background: rgba(239, 71, 111, 0.18);
                        }}
                        button[hidden] {{ display: none; }}
                    </style>
                    <button type="button" aria-label="{label}" title="{label}">{icon}</button>
                    <script>
                        const appWindow = window.parent;
                        const button = document.querySelector("button");
                        const direction = {direction};
                        const picks = appWindow.document.querySelector(
                            '[class*="st-key-quick_picks_list"]'
                        );
                        function updateVisibility() {{
                            if (!picks) {{
                                button.hidden = true;
                                return;
                            }}
                            const maxScroll = picks.scrollWidth - picks.clientWidth;
                            const leftFrame = appWindow.document.querySelector(
                                '[class*="st-key-quick_picks_previous"] iframe'
                            );
                            const rightFrame = appWindow.document.querySelector(
                                '[class*="st-key-quick_picks_next"] iframe'
                            );
                            const leftButton = leftFrame?.contentDocument.querySelector("button");
                            const rightButton = rightFrame?.contentDocument.querySelector("button");
                            const leftWrapper = leftFrame?.closest(
                                '[class*="st-key-quick_picks_previous"]'
                            );
                            const rightWrapper = rightFrame?.closest(
                                '[class*="st-key-quick_picks_next"]'
                            );
                            const showLeft = maxScroll > 1 && picks.scrollLeft > 1;
                            const showRight = maxScroll > 1 && picks.scrollLeft < maxScroll - 1;
                            if (leftButton) {{
                                leftButton.hidden = !showLeft;
                            }}
                            if (rightButton) {{
                                rightButton.hidden = !showRight;
                            }}
                            if (leftWrapper) {{
                                leftWrapper.style.display = showLeft ? "block" : "none";
                            }}
                            if (rightWrapper) {{
                                rightWrapper.style.display = showRight ? "block" : "none";
                            }}
                        }}
                        button.addEventListener("click", () => {{
                            if (picks) {{
                                const firstCard = picks.querySelector(
                                    '[data-testid="stElementContainer"]'
                                );
                                const cardWidth = firstCard?.getBoundingClientRect().width
                                    || picks.clientWidth / 4;
                                const gap = parseFloat(getComputedStyle(picks).columnGap) || 0;
                                const pageWidth = cardWidth * 4 + gap * 3;
                                picks.scrollLeft += direction * pageWidth;
                                updateVisibility();
                            }}
                        }});
                        if (picks) {{
                            picks.addEventListener("scroll", updateVisibility, {{ passive: true }});
                        }}
                        updateVisibility();
                    </script>
                    """,
                    height=36,
                    width=36,
                    scrolling=False,
                )

    daily_mix = st.session_state.get("daily_mix_tracks", [])
    if daily_mix:
        st.markdown('<div class="section-heading"><span>YOUR DAILY MIX</span></div>', unsafe_allow_html=True)
        with st.container(key="daily_mix_carousel"):
            with st.container(key="daily_mix_list"):
                for track in daily_mix[:8]:
                    play_key = f"daily_mix_play_{track['videoId']}"
                    with st.container(key=f"daily_mix_item_{track['videoId']}"):
                        st.markdown(
                            f"""
                            <div class="track-card" role="button" tabindex="0"
                                 aria-label="Play {escape(track.get('title', 'Unknown Track'), quote=True)}"
                                 data-musico-play-button-key="{escape(play_key, quote=True)}">
                                <img src="{escape(track.get('thumb', ''), quote=True)}" alt="">
                                <strong>{escape(track.get('title', 'Unknown Track')[:42])}</strong>
                                <span>{escape(track.get('artist', 'Unknown Artist')[:40])}</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        with st.container(key=f"daily_mix_actions_{track['videoId']}"):
                            play_col, queue_col = st.columns(2, gap="small")
                            with play_col:
                                st.button(
                                    "Listen",
                                    key=play_key,
                                    use_container_width=True,
                                    on_click=play_track,
                                    args=(track,),
                                )
                            with queue_col:
                                st.button(
                                    "Queue",
                                    key=f"daily_mix_queue_{track['videoId']}",
                                    use_container_width=True,
                                    on_click=enqueue_track,
                                    args=(track,),
                                )
            _render_horizontal_carousel_controls(
                "daily_mix_carousel",
                "daily_mix_list",
                "daily_mix_item_",
                "Daily Mix",
            )
    if recent_tracks:
        st.markdown(
            '<div class="section-heading home-recent-heading"><span>RECENTLY PLAYED</span></div>',
            unsafe_allow_html=True,
        )
        seen_recent = set()
        unique_recent = []
        for track in recent_tracks:
            if track.get("videoId") not in seen_recent:
                seen_recent.add(track.get("videoId"))
                unique_recent.append(track)
        with st.container(key="recent_tracks_carousel"):
            with st.container(key="recent_tracks_list"):
                for index, track in enumerate(unique_recent[:8]):
                    play_key = f"recent_play_{index}_{track['videoId']}"
                    with st.container(key=f"recent_track_item_{track['videoId']}"):
                        st.markdown(
                            f"""
                            <div class="track-card" role="button" tabindex="0"
                                 aria-label="Play {escape(track.get('title', 'Unknown Track'), quote=True)}"
                                 data-musico-play-button-key="{escape(play_key, quote=True)}">
                                <img src="{escape(track.get('thumb', ''), quote=True)}" alt="">
                                <strong>{escape(track.get('title', 'Unknown Track')[:42])}</strong>
                                <span>{escape(track.get('artist', 'Unknown Artist')[:40])}</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        with st.container(key=f"recent_track_actions_{track['videoId']}"):
                            listen_col, queue_col = st.columns(2, gap="small")
                            with listen_col:
                                st.button(
                                    "Listen again",
                                    key=play_key,
                                    use_container_width=True,
                                    on_click=play_track,
                                    args=(track,),
                                )
                            with queue_col:
                                st.button(
                                    "Queue",
                                    key=f"recent_queue_{index}_{track['videoId']}",
                                    use_container_width=True,
                                    on_click=enqueue_track,
                                    args=(track,),
                                )
            _render_horizontal_carousel_controls(
                "recent_tracks_carousel",
                "recent_tracks_list",
                "recent_track_item_",
                "Recently played",
            )

    st.markdown('<div class="section-heading"><span>TRENDING SONGS</span></div>', unsafe_allow_html=True)
    try:
        home_tracks = get_home_tracks()
    except Exception as exc:
        home_tracks = []
        st.warning(f"Couldn't load trending songs right now: {exc}")

    if home_tracks:
        saved_track_ids = {
            saved.get("videoId") for saved in get_saved_tracks()
        }
        home_track_columns = st.columns(4)
        for index, track in enumerate(home_tracks):
            with home_track_columns[index % 4]:
                st.markdown(
                    f"""
                    <div class="track-card home-track-card">
                        <img src="{escape(track['thumb'], quote=True)}" alt="">
                        <strong>{escape(track['title'][:42])}</strong>
                        <span>{escape(track['artist'][:40])}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.container(key=f"home_track_actions_{track['videoId']}"):
                    listen_col, save_col = st.columns(2, gap="small")
                    with listen_col:
                        st.button(
                            "Listen",
                            key=f"home_listen_{track['videoId']}",
                            on_click=listen_to_track,
                            args=(track,),
                            use_container_width=True,
                        )
                    st.button(
                        "＋  Add to queue",
                        key=f"home_queue_{track['videoId']}",
                        use_container_width=True,
                        on_click=enqueue_track,
                        args=(track,),
                    )
                    with save_col:
                        if track["videoId"] in saved_track_ids:
                            st.button(
                                "✓ Saved",
                                key=f"home_save_{track['videoId']}",
                                disabled=True,
                                use_container_width=True,
                            )
                        else:
                            st.button(
                                "＋ Save",
                                key=f"home_save_{track['videoId']}",
                                help="Save this song to your library",
                                use_container_width=True,
                                on_click=save_track_from_button,
                                args=(track,),
                            )
    else:
        st.info("No trending songs are available right now. Try a category or search for a song.")

    st.markdown(
        """
        <div class="welcome-card">
            <div>
                <span class="welcome-kicker">YOUR SOUNDTRACK STARTS HERE</span>
                <h2>Search. Listen. Discover.</h2>
                <p>Find a song and Musico will create your next listening moment.</p>
            </div>
            <div class="welcome-art">♪</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
