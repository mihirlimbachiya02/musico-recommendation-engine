import streamlit as st


def render_track_card_click_bridge():
    st.components.v1.html(
        """
        <script>
            (() => {
                const appWindow = window.parent;
                appWindow.__musicoTrackCardActionHandler = (event) => {
                    const target = event.target instanceof appWindow.Element
                        ? event.target
                        : event.target?.parentElement;
                    const card = target?.closest(
                        "[data-musico-play-button-key]"
                    );
                    if (!card) return;
                    if (
                        event.type === "keydown"
                        && event.key !== "Enter"
                        && event.key !== " "
                    ) {
                        return;
                    }
                    if (event.type === "keydown") {
                        event.preventDefault();
                    }

                    const buttonKey = card.dataset.musicoPlayButtonKey;
                    const buttonContainer = appWindow.document.getElementsByClassName(
                        `st-key-${buttonKey}`
                    )[0];
                    const button = buttonContainer?.querySelector("button");
                    if (button && !button.disabled) {
                        button.click();
                    }
                };

                if (!appWindow.__musicoTrackCardActionListener) {
                    const dispatch = (event) =>
                        appWindow.__musicoTrackCardActionHandler?.(event);
                    appWindow.document.addEventListener("click", dispatch, true);
                    appWindow.document.addEventListener("keydown", dispatch, true);
                    appWindow.__musicoTrackCardActionListener = dispatch;
                }
            })();
        </script>
        """,
        height=0,
    )
