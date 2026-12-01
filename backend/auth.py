"""Configure user sign-in."""

import os

from streamlit.errors import StreamlitSecretNotFoundError


def authenticate(st):
    deployment_env = os.environ.get("MUSICO_ENV", "development").strip().lower()
    is_production = deployment_env == "production"
    dev_auth_bypass = (
        not is_production
        and os.environ.get("MUSICO_DEV_AUTH_BYPASS", "").strip() == "1"
    )
    require_database = is_production or not dev_auth_bypass

    if dev_auth_bypass:
        return (
            "local-development-user",
            "Local development",
            "",
            dev_auth_bypass,
            require_database,
        )

    try:
        auth_configured = "auth" in st.secrets
    except StreamlitSecretNotFoundError:
        auth_configured = False

    if not auth_configured:
        st.title("Musico sign-in setup required")
        st.error(
            "Configure Google OpenID Connect under [auth] in Streamlit secrets before "
            "using this account-based app."
        )
        st.stop()

    if not st.user.is_logged_in:
        with st.container(key="auth_page"):
            feature_column, login_column = st.columns([1.08, 0.92], gap="large")
            with feature_column:
                st.markdown(
                    """
                    <section class="auth-showcase">
                        <div class="auth-brand">
                            <span class="auth-brand-mark">M</span>
                            <span>musico</span>
                        </div>
                        <div class="auth-copy">
                            <span class="auth-eyebrow">YOUR SOUND. YOUR SPACE.</span>
                            <h1>Find the music<br>that feels like <em>you.</em></h1>
                            <p>Discover your next favorite, build playlists, and keep your music close.</p>
                        </div>
                        <div class="auth-player">
                            <div class="auth-album-art"><span>♫</span></div>
                            <div class="auth-track">
                                <strong>A little more you</strong>
                                <span>YOUR PERSONAL SOUNDTRACK</span>
                            </div>
                            <div class="auth-wave" aria-hidden="true">
                                <i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i>
                            </div>
                        </div>
                        <div class="auth-orbit auth-orbit-one"></div>
                        <div class="auth-orbit auth-orbit-two"></div>
                    </section>
                    """,
                    unsafe_allow_html=True,
                )
            with login_column:
                with st.container(key="auth_login_card"):
                    st.markdown(
                        """
                        <div class="auth-card-heading">
                            <span class="auth-eyebrow">WELCOME IN</span>
                            <h2>Make yourself<br>at home.</h2>
                            <p>Sign in to step into your private Musical Den.</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.button(
                        "Continue with Google",
                        key="auth_google_button",
                        type="secondary",
                        on_click=st.login,
                        args=("google",),
                        use_container_width=True,
                    )
        st.stop()
        st.stop()

    authenticated_user = st.user.to_dict()
    user_subject = authenticated_user.get("sub")
    user_issuer = authenticated_user.get("iss")
    if not user_subject or not user_issuer:
        st.error("The identity provider did not return a valid user identity.")
        st.stop()

    current_user_id = f"{user_issuer}:{user_subject}"
    current_user_name = (
        authenticated_user.get("name")
        or authenticated_user.get("email")
        or "Musico user"
    )
    current_user_email = authenticated_user.get("email", "")
    return (
        current_user_id,
        current_user_name,
        current_user_email,
        dev_auth_bypass,
        require_database,
    )
