import os
import random
import streamlit as st
from streamlit_option_menu import option_menu
from groq import Groq
from auth import show_login_page



WORDS = {
    "Animal": ["lion", "dog", "cat", "horse", "tiger"],
    "Sport": ["boxing", "swimming", "football", "tennis", "golf"],
    "Plant": ["lily", "rose", "orchid", "sunflower", "tulip"],
    "Country": ["oman", "qatar", "china", "india", "spain"],
}



def scramble(word: str) -> str:
    """Scramble a word by shuffling its letters."""
    letters = list(word)
    random.shuffle(letters)
    scrambled = "".join(letters)
    return scrambled if scrambled != word else scramble(word)


def get_hint(word: str) -> str:
    """Get a hint for the word using Groq API."""
    try:
        api_key = os.getenv(
            "GROQ_API_KEY", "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"
        )
        client = Groq(api_key=api_key)
        prompt = (
            f"simple, clear, short hint for the word: {word} without mentioning the word"
        )

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=1,
            max_completion_tokens=50,
            stream=False,
        )

        return completion.choices[0].message.content
    except Exception as exc:  # pragma: no cover - external call
        return f"Error: Could not retrieve hint. ({exc.__class__.__name__})"


def initialize_word(category: str, words_list: list[str], current_word: str | None = None):
    """Select a new word and reset game state."""
    new_word = random.choice(words_list)
    while new_word == current_word and len(words_list) > 1:
        new_word = random.choice(words_list)

    st.session_state.word = new_word
    st.session_state.scrambled = scramble(st.session_state.word)
    st.session_state.current_category = category
    st.session_state.hint_shown = False
    st.session_state.hint_text = ""
    st.session_state.word_correct = False
    st.session_state.guess_key = f"guess_input_{random.randint(0, 1_000_000)}"
    st.session_state.last_guess_status = ""



def handle_check_answer(guess: str):
    """Process the user's guess and update state."""
    if not guess:
        st.session_state.last_guess_status = "empty"
        st.rerun()
        return

    if guess.lower() == st.session_state.word.lower():
        st.session_state.word_correct = True
        st.session_state.score += 1
        st.session_state.last_guess_status = "correct"
    else:
        st.session_state.word_correct = False
        st.session_state.last_guess_status = "incorrect"

    st.rerun()


def handle_next_word():
    """Move to the next word and reset game elements."""
    initialize_word(
        st.session_state.current_category,
        WORDS[st.session_state.current_category],
        st.session_state.word,
    )
    st.rerun()


def handle_show_hint():
    """Fetch and display a hint."""
    if not st.session_state.hint_shown:
        st.session_state.hint_text = get_hint(st.session_state.word)
        st.session_state.hint_shown = True
        st.rerun()



def _require_login(auth_page):
    """Stop rendering the game if user is not logged in."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if not st.session_state.logged_in:
        auth_page()
        st.stop()


def _init_game_state(category: str, words_list: list[str]):
    """Ensure base game state exists."""
    if "word" not in st.session_state:
        st.session_state.score = 0
        initialize_word(category, words_list)


def render_game(auth_page):
    """Render the full game UI."""
    _require_login(auth_page)

    with st.sidebar:
        st.header("Word Category 📚")
        category = option_menu(
            menu_title=None,
            options=list(WORDS.keys()),
            icons=[None] * len(WORDS),
        )

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.name = None
            st.rerun()

    words_list = WORDS[category]
    _init_game_state(category, words_list)

    if st.session_state.current_category != category:
        initialize_word(category, words_list, st.session_state.word)

    st.title("Scrambled Word Game 🔠")
    st.markdown(f"### 👋 Hello, {st.session_state.get('username', 'User')}!")
    st.markdown("---")

    st.markdown(
        f"**Category:** **`{category}`** | **⭐ Score:** **`{st.session_state.score}`**"
    )
    st.markdown("---")
    st.subheader(f"Unscramble this: **`{st.session_state.scrambled}`**")

    if st.session_state.hint_shown:
        st.info(f"💡 Hint: {st.session_state.hint_text}")

    status = st.session_state.last_guess_status
    if status == "correct":
        st.balloons()
        st.success(f"🎉 Correct! The word was **{st.session_state.word.upper()}**.")
    elif status == "incorrect":
        st.warning("❌ Incorrect guess. Try again or use a hint!")
    elif status == "empty":
        st.warning("Please enter a guess first!")
        st.session_state.last_guess_status = ""

    st.markdown("---")

    guess = st.text_input(
        "**Your Guess** (Press Enter to Check):",
        key=st.session_state.guess_key,
        on_change=lambda: handle_check_answer(st.session_state[st.session_state.guess_key]),
    )

    col1, col2 = st.columns(2)
    with col1:
        if not st.session_state.word_correct:
            if st.button("✓ Check Answer", type="primary", use_container_width=True):
                handle_check_answer(st.session_state[st.session_state.guess_key])

    with col2:
        if st.session_state.word_correct:
            if st.button("➡️ Next Word", use_container_width=True):
                handle_next_word()
        elif not st.session_state.hint_shown:
            if st.button("💡 Get Hint", use_container_width=True):
                handle_show_hint()
        else:
            st.button("💡 Hint Shown", disabled=True, use_container_width=True)


