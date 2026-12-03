from types import SimpleNamespace

import streamlit as st

from backend.auth import authenticate
from backend.config import CATEGORY_ICONS, MUSIC_CATEGORIES
from backend.components.playlist_actions import render_track_playlist_add_panel
from backend.database import init_db
from backend.library import LibraryRepository
from backend.music import (
    get_album_details,
    get_artist_details,
    get_daily_mix,
    get_home_tracks,
    get_recommendations,
    search_tracks,
)
from backend.navigation import (
    navigate_to,
    restore_route_from_url,
)
from backend.pages.home import render as render_home
from backend.pages.album_detail import render as render_album_detail
from backend.pages.artist_detail import render as render_artist_detail
from backend.pages.catalog_results import render as render_catalog_results
from backend.pages.library import render as render_library
from backend.pages.player import render as render_player
from backend.pages.playlist_detail import render as render_playlist_detail


st.set_page_config(
    page_title="Musico",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="auto",
)


def local_css(file_name):
    try:
        with open(file_name, encoding="utf-8") as css_file:
            st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


local_css("style.css")

(
    current_user_id,
    current_user_name,
    current_user_email,
    DEV_AUTH_BYPASS,
    REQUIRE_DATABASE,
) = authenticate(st)

db, db_error = init_db()
playlist_col = db.my_playlist if db is not None else None
playlists_col = db.playlists if db is not None else None

if REQUIRE_DATABASE and db is None:
    st.title("Musico is temporarily unavailable")
    st.error(
        "Persistent storage is unavailable. Please try again later; no local fallback "
        "will be used for production accounts."
    )
    st.stop()

library = LibraryRepository(
    current_user_id,
    playlist_col,
    playlists_col,
    REQUIRE_DATABASE,
    db.recently_played if db is not None else None,
)
get_saved_tracks = library.get_saved_tracks
save_track = library.save_track
remove_track = library.remove_track
clear_library = library.clear_library
get_playlists = library.get_playlists
create_playlist = library.create_playlist
update_playlist = library.update_playlist
delete_playlist = library.delete_playlist
add_tracks_to_playlists = library.add_tracks_to_playlists
remove_track_from_playlist = library.remove_track_from_playlist
set_track_tags = library.set_track_tags
record_play = library.record_play
get_recently_played = library.get_recently_played

if "results" not in st.session_state:
    st.session_state.results = []
if "selected_track" not in st.session_state:
    st.session_state.selected_track = None
if "search_value" not in st.session_state:
    st.session_state.search_value = ""
if "search_input" not in st.session_state:
    st.session_state.search_input = ""
if "page" not in st.session_state:
    st.session_state.page = "home"
if "saved_tracks" not in st.session_state:
    st.session_state.saved_tracks = []
if "mongo_unavailable" not in st.session_state:
    st.session_state.mongo_unavailable = False
if "active_playlist_id" not in st.session_state:
    st.session_state.active_playlist_id = None
if "delete_playlist_confirm" not in st.session_state:
    st.session_state.delete_playlist_confirm = None
if "editing_playlist_id" not in st.session_state:
    st.session_state.editing_playlist_id = None
if "show_create_playlist_form" not in st.session_state:
    st.session_state.show_create_playlist_form = False
if "results_query" not in st.session_state:
    st.session_state.results_query = ""
if "play_queue" not in st.session_state:
    st.session_state.play_queue = []
if "persistent_player_history" not in st.session_state:
    st.session_state.persistent_player_history = []
if "persistent_player_forward" not in st.session_state:
    st.session_state.persistent_player_forward = []
if "background_player_autoplay_track_id" not in st.session_state:
    st.session_state.background_player_autoplay_track_id = None
if "search_filter" not in st.session_state:
    st.session_state.search_filter = "Songs"
if "search_language" not in st.session_state:
    st.session_state.search_language = "Any language"


restore_route_from_url()

st.components.v1.html(
    """
    <script>
    const appWindow = window.parent;
    if (!appWindow.__musicoHistorySyncInstalled) {
        appWindow.__musicoHistorySyncInstalled = true;
        appWindow.addEventListener("popstate", () => appWindow.location.reload());
    }
    if (!appWindow.__musicoLibraryMenuDismissInstalled) {
        appWindow.__musicoLibraryMenuDismissInstalled = true;
        appWindow.document.addEventListener("pointerdown", (event) => {
            const target = event.target instanceof appWindow.Element ? event.target : null;
            if (!target) {
                return;
            }
            const menu = target.closest('[class*="st-key-library_track_menu_"]');
            if (menu) {
                return;
            }
            if (target.closest('[class*="st-key-library_page_more_"]')) {
                return;
            }
            const openMenu = appWindow.document.querySelector(
                '[class*="st-key-library_track_menu_"]'
            );
            const dismissButton = openMenu?.querySelector(
                '[class*="st-key-library_page_dismiss_"] button'
            );
            dismissButton?.click();
        });
    }
    </script>
    """,
    height=0,
)


def return_to_home():
    navigate_to("home")
    st.session_state.search_value = ""
    st.session_state.search_input = ""


def open_results(query=None, filter_type=None, language=None):
    query = query if query is not None else st.session_state.results_query
    query = query.strip()
    selected_filter = filter_type or st.session_state.search_filter
    selected_language = language or st.session_state.search_language
    st.session_state.results = search_tracks(
        query,
        filter_type={
            "Songs": "songs",
            "Videos": "videos",
            "Artists": "artists",
            "Albums": "albums",
        }.get(selected_filter, "songs"),
        language=selected_language,
    )
    st.session_state.selected_track = (
        st.session_state.results[0]
        if st.session_state.results
        and st.session_state.results[0].get("item_type") == "track"
        else None
    )
    if st.session_state.selected_track:
        st.session_state.last_history_video_id = None
    st.session_state.results_query = query
    st.session_state.search_value = ""
    navigate_to(
        "results",
        query=query,
        track_id=(st.session_state.selected_track or {}).get("videoId", ""),
    )


def choose_quick_pick(query):
    open_results(query, "Songs", "Any language")


def listen_to_track(track):
    play_track(track)


def play_track(track):
    track = {**track, "item_type": "track"}
    st.session_state.selected_track = track
    st.session_state.results = [track]
    st.session_state.results_query = ""
    st.session_state.search_value = ""
    st.session_state.background_player_autoplay_track_id = track["videoId"]
    st.session_state.last_history_video_id = None
    st.session_state.scroll_to_now_playing = True
    navigate_to("results", track_id=track["videoId"])


def enqueue_track(track):
    if not track.get("videoId"):
        st.error("This item cannot be added to the play queue.")
        return
    queue = st.session_state.play_queue
    if any(item.get("videoId") == track["videoId"] for item in queue):
        st.toast("This track is already in your queue")
        return
    if len(queue) >= 100:
        st.error("Your play queue can contain up to 100 tracks.")
        return
    queue.append(track)
    st.toast(f"Added {track.get('title', 'track')} to the queue")


def remove_queued_track(index):
    queue = st.session_state.play_queue
    if 0 <= index < len(queue):
        queue.pop(index)


def play_next_queued():
    queue = st.session_state.play_queue
    if not queue:
        st.info("Your play queue is empty.")
        return
    next_track = queue.pop(0)
    play_track(next_track)


def _push_player_history(history, track):
    if not track or not track.get("videoId"):
        return
    if history and history[-1].get("videoId") == track["videoId"]:
        return
    history.append(track)
    del history[:-100]


def _remember_persistent_track(track):
    current_track = st.session_state.get("persistent_player_track")
    if current_track and current_track.get("videoId") != track.get("videoId"):
        _push_player_history(st.session_state.persistent_player_history, current_track)
        st.session_state.persistent_player_forward = []
    st.session_state.persistent_player_track = track


def _set_background_player_track(track):
    st.session_state.persistent_player_track = track
    st.session_state.selected_track = track
    st.session_state.last_history_video_id = (
        track["videoId"] if record_play(track) else None
    )
    st.session_state.scroll_to_now_playing = False
    st.session_state.background_player_autoplay_track_id = track["videoId"]


def play_background_previous():
    current_track = st.session_state.get("persistent_player_track")
    history = st.session_state.persistent_player_history
    previous_track = history.pop() if history else None

    if not previous_track:
        recent_tracks = get_recently_played()
        current_video_id = (current_track or {}).get("videoId")
        current_index = next(
            (
                index
                for index, track in enumerate(recent_tracks)
                if track.get("videoId") == current_video_id
            ),
            -1,
        )
        older_tracks = recent_tracks[current_index + 1 :] if current_index >= 0 else recent_tracks
        previous_track = next(
            (
                track
                for track in older_tracks
                if track.get("videoId") and track.get("videoId") != current_video_id
            ),
            None,
        )

    if not previous_track:
        st.toast("There is no previous track to play")
        return

    _push_player_history(st.session_state.persistent_player_forward, current_track)
    _set_background_player_track(previous_track)


def play_background_next():
    current_track = st.session_state.get("persistent_player_track")
    forward_tracks = st.session_state.persistent_player_forward
    queue = st.session_state.play_queue
    next_track = forward_tracks.pop() if forward_tracks else None

    if not next_track and queue:
        next_track = queue.pop(0)

    if not next_track:
        current_video_id = (current_track or {}).get("videoId")
        results = st.session_state.results
        current_index = next(
            (
                index
                for index, track in enumerate(results)
                if track.get("videoId") == current_video_id
            ),
            -1,
        )
        if current_index >= 0 and current_index + 1 < len(results):
            next_track = results[current_index + 1]

    if not next_track:
        st.toast("There is no next track in your queue or current results")
        return

    _push_player_history(st.session_state.persistent_player_history, current_track)
    _set_background_player_track(next_track)


def open_artist(artist_id, artist_name=""):
    st.session_state.selected_artist_id = artist_id
    st.session_state.selected_artist_name = artist_name
    navigate_to("artist")


def open_album(album_id, album_name=""):
    st.session_state.selected_album_id = album_id
    st.session_state.selected_album_name = album_name
    navigate_to("album")


def save_track_from_button(track):
    if save_track(track):
        st.toast(f"Saved {track['title']} to your library")


def open_playlists():
    navigate_to("playlists")


def open_playlist(playlist_id):
    st.session_state.active_playlist_id = playlist_id
    navigate_to("playlist", playlist_id=playlist_id)


page_actions = SimpleNamespace(
    MUSIC_CATEGORIES=MUSIC_CATEGORIES,
    add_tracks_to_playlists=add_tracks_to_playlists,
    choose_quick_pick=choose_quick_pick,
    clear_library=clear_library,
    create_playlist=create_playlist,
    delete_playlist=delete_playlist,
    get_home_tracks=get_home_tracks,
    get_album_details=get_album_details,
    get_artist_details=get_artist_details,
    get_daily_mix=get_daily_mix,
    get_playlists=get_playlists,
    get_recently_played=get_recently_played,
    get_recommendations=get_recommendations,
    get_saved_tracks=get_saved_tracks,
    listen_to_track=listen_to_track,
    play_track=play_track,
    play_background_previous=play_background_previous,
    play_background_next=play_background_next,
    enqueue_track=enqueue_track,
    remove_queued_track=remove_queued_track,
    play_next_queued=play_next_queued,
    record_play=record_play,
    open_artist=open_artist,
    open_album=open_album,
    navigate_to=navigate_to,
    open_playlist=open_playlist,
    open_playlists=open_playlists,
    playlist_col=playlist_col,
    remove_track=remove_track,
    remove_track_from_playlist=remove_track_from_playlist,
    render_track_playlist_add_panel=render_track_playlist_add_panel,
    return_to_home=return_to_home,
    save_track_from_button=save_track_from_button,
    set_track_tags=set_track_tags,
    update_playlist=update_playlist,
)


with st.sidebar:
    st.markdown(
        """
        <a class="brand brand-link" href="?view=home" aria-label="Musico home">
            <div class="brand-mark">M</div>
            <div>
                <div class="brand-name">Musico</div>
            </div>
        </a>
        """,
        unsafe_allow_html=True,
    )
    home_nav_state = "active" if st.session_state.page == "home" else "idle"
    library_nav_state = (
        "active"
        if st.session_state.page in ("library", "playlist_detail")
        else "idle"
    )
    with st.container(key=f"sidebar_home_nav_{home_nav_state}"):
        st.button(
            "⌂   Home / Discover",
            key="home_nav",
            on_click=return_to_home,
            use_container_width=True,
        )
    with st.container(key=f"sidebar_library_nav_{library_nav_state}"):
        st.button(
            "♫   Your Library",
            key="library_nav",
            on_click=open_playlists,
            use_container_width=True,
        )
    st.markdown(
        '<div class="sidebar-category-heading">EXPLORE BY MOOD, GENRE & LANGUAGE</div>',
        unsafe_allow_html=True,
    )
    with st.container(key="sidebar_category_list"):
        for category_label, category_query in MUSIC_CATEGORIES:
            st.button(
                f"{CATEGORY_ICONS[category_label]}  {category_label}",
                key=f"sidebar_category_{category_label}",
                on_click=choose_quick_pick,
                args=(category_query,),
                use_container_width=True,
            )
    with st.container(key="sidebar_queue"):
        with st.expander(f"Play queue · {len(st.session_state.play_queue)}", expanded=False):
            if st.session_state.play_queue:
                if st.button("▶  Play next", key="queue_play_next", use_container_width=True):
                    play_next_queued()
                    st.rerun()
                for queue_index, queued_track in enumerate(st.session_state.play_queue[:8]):
                    queue_col, remove_queue_col = st.columns([5, 1], gap="small")
                    with queue_col:
                        st.caption(queued_track.get("title", "Queued track"))
                    with remove_queue_col:
                        st.button(
                            "×",
                            key=f"queue_remove_{queue_index}_{queued_track.get('videoId', '')}",
                            help="Remove from queue",
                            on_click=remove_queued_track,
                            args=(queue_index,),
                        )
                if st.button("Clear queue", key="queue_clear", use_container_width=True):
                    st.session_state.play_queue = []
                    st.rerun()
            else:
                st.caption("Add tracks from Home, search, or your library.")
    with st.container(key="sidebar_profile"):
        with st.popover("Profile", help="Open your user profile"):
            st.markdown("### User profile")
            st.write(current_user_name)
            if current_user_email:
                st.caption(current_user_email)
            if DEV_AUTH_BYPASS:
                st.caption("Local development account")
            else:
                st.button(
                    "Sign out",
                    key="profile_sign_out",
                    on_click=st.logout,
                    use_container_width=True,
                )

st.components.v1.html(
    """
    <script>
        const appWindow = window.parent;
        if (!appWindow.__musicoMobileSidebarCloseHandler) {
            appWindow.__musicoMobileSidebarCloseHandler = true;
            appWindow.document.addEventListener("click", (event) => {
                if (appWindow.innerWidth > 800) return;
                const target = event.target instanceof appWindow.Element
                    ? event.target
                    : event.target?.parentElement;
                const sidebarButton = target?.closest(
                    '[data-testid="stSidebar"] button'
                );
                if (!sidebarButton) return;

                appWindow.setTimeout(() => {
                    if (appWindow.innerWidth > 800) return;
                    const sidebar = appWindow.document.querySelector(
                        '[data-testid="stSidebar"]'
                    );
                    const collapseButton = appWindow.document.querySelector(
                        '[data-testid="stSidebarCollapseButton"] button'
                    );
                    if (sidebar?.getAttribute("aria-expanded") === "true") {
                        collapseButton?.click();
                    }
                }, 120);
            }, true);
        }
    </script>
    """,
    height=0,
)


st.markdown(
    """
    <div class="topbar">
        <div>
            <span class="eyebrow">DISCOVER SOMETHING NEW</span>
            <h1>Find your next favorite</h1>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("search", clear_on_submit=False):
    icon_col, search_col, filter_col, language_col, button_col = st.columns(
        [0.55, 5.2, 1.2, 1.45, 1.1],
        gap="small",
    )
    with icon_col:
        st.markdown(
            """
            <div class="search-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" focusable="false">
                    <circle cx="10.8" cy="10.8" r="6.8"></circle>
                    <path d="m16 16 4.2 4.2"></path>
                </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with search_col:
        query = st.text_input(
            "Search for music",
            placeholder="Search songs, artists or albums",
            label_visibility="collapsed",
            key="search_input",
        )
    with filter_col:
        search_filter = st.selectbox(
            "Search type",
            ("Songs", "Videos", "Artists", "Albums"),
            key="search_filter",
            label_visibility="collapsed",
        )
    with language_col:
        search_language = st.selectbox(
            "Language",
            (
                "Any language",
                "English",
                "Hindi",
                "Gujarati",
                "Punjabi",
                "Tamil",
                "Telugu",
                "Bengali",
                "Marathi",
                "Kannada",
                "Malayalam",
            ),
            key="search_language",
            label_visibility="collapsed",
        )
    with button_col:
        submitted = st.form_submit_button("Search", use_container_width=True)

if submitted:
    open_results(query, search_filter, search_language)

triggered_query = st.session_state.search_value
if triggered_query and (
    triggered_query.strip() != st.session_state.results_query or not st.session_state.results
):
    open_results(triggered_query)

is_catalog_results_page = bool(
    st.session_state.results
    and st.session_state.results[0].get("item_type") != "track"
    and not st.session_state.selected_track
)
player_page_visible = (
    st.session_state.page == "results" and not is_catalog_results_page
)
if player_page_visible and st.session_state.results:
    active_track = (
        st.session_state.selected_track
        or st.session_state.get("persistent_player_track")
        or st.session_state.results[0]
    )
    if active_track.get("videoId"):
        _remember_persistent_track(active_track)
elif (
    st.session_state.selected_track
    and st.session_state.selected_track.get("videoId")
    and not st.session_state.get("persistent_player_track")
):
    _remember_persistent_track(st.session_state.selected_track)

with st.container(key="persistent_player_page"):
    render_player(page_actions, visible=player_page_visible)

if st.session_state.page == "home":
    render_home(page_actions)
elif st.session_state.page == "library":
    render_library(page_actions)
elif st.session_state.page == "playlist_detail":
    render_playlist_detail(page_actions)
elif st.session_state.page == "artist_detail":
    render_artist_detail(page_actions)
elif st.session_state.page == "album_detail":
    render_album_detail(page_actions)
elif is_catalog_results_page:
    render_catalog_results(page_actions)
