import streamlit as st
from auth import show_login_page
from game import render_game


def main():
    """Entry point for the app."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if st.session_state.logged_in:
        render_game(show_login_page)
    else:
        show_login_page()


if __name__ == "__main__":
    main()

