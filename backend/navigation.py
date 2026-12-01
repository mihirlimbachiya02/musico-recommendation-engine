import streamlit as st

from .config import ROUTE_PAGES


def current_route():
    return {
        "view": st.query_params.get("view", "home"),
        "q": st.query_params.get("q", ""),
        "track": st.query_params.get("track", ""),
        "playlist_id": st.query_params.get("playlist_id", ""),
    }


def navigate_to(view, query="", track_id="", playlist_id=""):
    if view not in ROUTE_PAGES:
        raise ValueError(f"Unknown view: {view}")

    st.session_state.page = ROUTE_PAGES[view]
    signature = (
        view,
        query,
        track_id,
        playlist_id,
    )
    params = {"view": view}
    if query:
        params["q"] = query
    if track_id:
        params["track"] = track_id
    if playlist_id:
        params["playlist_id"] = playlist_id
    route = current_route()
    if any(route.get(key, "") != value for key, value in params.items()) or any(
        key not in params for key, value in route.items() if value
    ):
        st.query_params.from_dict(params)
    st.session_state.route_signature = signature


def restore_route_from_url():
    if "route_signature" not in st.session_state:
        st.query_params.clear()
        st.session_state.page = "home"
        st.session_state.active_playlist_id = None
        st.session_state.search_value = ""
        st.session_state.search_input = ""
        st.session_state.route_signature = ("home", "", "", "")
        return

    route = current_route()
    view = route["view"] if route["view"] in ROUTE_PAGES else "home"
    signature = (view, route["q"], route["track"], route["playlist_id"])
    if (
        st.session_state.get("route_signature") == signature
        and st.session_state.get("page") == ROUTE_PAGES[view]
    ):
        return

    st.session_state.page = ROUTE_PAGES[view]
    st.session_state.route_signature = signature
    if view == "playlist":
        st.session_state.active_playlist_id = route["playlist_id"] or None
    elif view == "results":
        st.session_state.active_playlist_id = None
        st.session_state.search_value = route["q"]
        st.session_state.search_input = route["q"]
        if route["q"] != st.session_state.results_query:
            st.session_state.results = []
            st.session_state.selected_track = None
        if route["track"]:
            selected = next(
                (
                    track
                    for track in st.session_state.results
                    if track.get("videoId") == route["track"]
                ),
                None,
            )
            if selected:
                st.session_state.selected_track = selected
            elif not st.session_state.selected_track or (
                st.session_state.selected_track.get("videoId") != route["track"]
            ):
                st.session_state.selected_track = None
        else:
            st.session_state.selected_track = None
    else:
        st.session_state.active_playlist_id = None
        st.session_state.search_value = ""
        st.session_state.search_input = ""
