"""Simple single-user login for a private Streamlit deployment."""
import hashlib
import hmac
import os
import streamlit as st


def _verify_password(password: str, stored: str) -> bool:
    """Verify PBKDF2 hash in the format salt_hex$hash_hex."""
    try:
        salt_hex, expected_hex = stored.split("$", 1)
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 310_000
        ).hex()
        return hmac.compare_digest(actual, expected_hex)
    except (ValueError, TypeError):
        return False


def require_login() -> None:
    """Stop rendering the app until the configured user signs in."""
    username = os.getenv("AUTH_USERNAME", "").strip()
    password_hash = os.getenv("AUTH_PASSWORD_HASH", "").strip()

    if not username or not password_hash:
        st.error(
            "Authentication is not configured. Set AUTH_USERNAME and "
            "AUTH_PASSWORD_HASH in your .env file. See README.md."
        )
        st.stop()

    if st.session_state.get("authenticated") and st.session_state.get("auth_user") == username:
        with st.sidebar:
            st.caption(f"Signed in as **{username}**")
            if st.button("Log out", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.auth_user = ""
                st.rerun()
        return

    st.markdown(
        "<div class='hero'><div class='eyebrow'>PRIVATE RESEARCH WORKSPACE</div>"
        "<h1>Equity Research <span>Intelligence</span></h1>"
        "<p>Sign in to access your research dashboard.</p></div>",
        unsafe_allow_html=True,
    )
    with st.form("login_form"):
        entered_user = st.text_input("Username")
        entered_password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

    if submitted:
        if hmac.compare_digest(entered_user, username) and _verify_password(entered_password, password_hash):
            st.session_state.authenticated = True
            st.session_state.auth_user = username
            st.rerun()
        else:
            st.error("Incorrect username or password.")
    st.stop()
