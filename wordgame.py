import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Ultimate Word Arena",
    page_icon="🎮",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f8f7f4;
}
section[data-testid="stSidebar"] {
    background-color: white;
    border-right: 1px solid #e5e5e5;
}
.stButton button {
    width: 100%;
    height: 45px;
    border-radius: 8px;
    border: none;
    background-color: #7F77DD;
    color: white;
    font-weight: 600;
}
.stButton button:hover {
    background-color: #655bcf;
    color: white;
}
.stTextInput input {
    height: 45px;
    border-radius: 8px;
}
.history-box {
    background: white;
    border-radius: 10px;
    padding: 15px;
    border: 1px solid #e5e5e5;
    height: 500px;
    overflow-y: auto;
}
</style>
""", unsafe_allow_html=True)

st.title("🎮 Ultimate Word Arena")
st.caption("🚀 Powered By Study Trigger | Python + Streamlit + Pandas")

@st.cache_data
def load_data():
    df = pd.read_csv("categories.csv")
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip().str.lower()
    return df

df_categories = load_data()
category_options = list(df_categories.columns)

if "game_started" not in st.session_state:
    st.session_state.game_started = False
    st.session_state.current_turn = 0
    st.session_state.current_category = ""
    st.session_state.last_word = ""
    st.session_state.used_words = set()
    st.session_state.match_history = []
    st.session_state.game_over = False
    st.session_state.scores = {}
    st.session_state.players = []
    st.session_state.pass_count = 0

def reset_game(category, players):
    st.session_state.game_started = True
    st.session_state.current_turn = 0
    st.session_state.current_category = category
    st.session_state.last_word = ""
    st.session_state.used_words = set()
    st.session_state.match_history = []
    st.session_state.game_over = False
    st.session_state.pass_count = 0
    st.session_state.players = players
    st.session_state.scores = {player: 50 for player in players}

st.sidebar.header("⚙️ Game Settings")

selected_category = st.sidebar.selectbox(
    "Choose Category",
    category_options
)

player_count = st.sidebar.selectbox(
    "Select Players",
    [1, 2, 3]
)

p1_name = st.sidebar.text_input(
    "Player 1 Name",
    "Player 1"
)
players = [p1_name]

if player_count >= 2:
    p2_name = st.sidebar.text_input(
        "Player 2 Name",
        "Player 2"
    )
    players.append(p2_name)

if player_count == 3:
    p3_name = st.sidebar.text_input(
        "Player 3 Name",
        "Player 3"
    )
    players.append(p3_name)

if player_count == 1:
    players.append("Computer")

if st.sidebar.button("🎮 Start New Game"):
    reset_game(selected_category, players)

left_col, right_col = st.columns([4, 2])

with left_col:
    if st.session_state.game_started:
        total_cards = len(st.session_state.scores) + 1
        cols = st.columns(total_cards)
        with cols[0]:
            st.info(f"📂 CATEGORY\n\n### {st.session_state.current_category.title()}")
        for idx, (player, score) in enumerate(st.session_state.scores.items()):
            with cols[idx + 1]:
                st.metric(player, score)

    st.write("")

    if st.session_state.game_started and not st.session_state.game_over:
        current_player = st.session_state.players[st.session_state.current_turn]
        st.success(f"🎯 Current Turn : {current_player}")

        if st.session_state.last_word:
            target_letter = st.session_state.last_word[-1].upper()
            st.info(f"Next word must start with '{target_letter}'")
        else:
            st.info("Start with any valid word")

        user_input = st.text_input(
            "Enter Word",
            placeholder="Type your word here..."
        ).strip().lower()

        btn1, btn2 = st.columns(2)
        with btn1:
            submit = st.button("Submit Word")
        with btn2:
            pass_btn = st.button("⏭ Pass")

        if pass_btn:
            st.session_state.scores[current_player] -= 10
            st.session_state.pass_count += 1
            st.session_state.match_history.append((current_player, "PASS"))
            if st.session_state.pass_count >= len(st.session_state.players):
                st.session_state.game_over = True
            else:
                st.session_state.current_turn = (st.session_state.current_turn + 1) % len(st.session_state.players)
            st.rerun()

        if submit:
            if not user_input:
                st.error("❌ Please enter a word")
            else:
                valid_words = set(df_categories[st.session_state.current_category].dropna())
                is_valid = user_input in valid_words
                is_unused = user_input not in st.session_state.used_words
                chain_ok = True

                if st.session_state.last_word:
                    chain_ok = user_input.startswith(st.session_state.last_word[-1])

                if is_valid and is_unused and chain_ok:
                    st.session_state.pass_count = 0
                    st.session_state.scores[current_player] += 10
                    st.session_state.used_words.add(user_input)
                    st.session_state.last_word = user_input
                    st.session_state.match_history.append((current_player, user_input))

                    if "Computer" in st.session_state.players and current_player != "Computer":
                        last_letter = user_input[-1]
                        comp_choices = [word for word in valid_words if (word.startswith(last_letter) and word not in st.session_state.used_words)]
                        if comp_choices:
                            comp_word = random.choice(comp_choices)
                            st.session_state.scores["Computer"] += 10
                            st.session_state.used_words.add(comp_word)
                            st.session_state.last_word = comp_word
                            st.session_state.match_history.append(("Computer", comp_word))
                        else:
                            st.session_state.scores["Computer"] -= 10
                            st.session_state.match_history.append(("Computer", "PASS"))
                    else:
                        st.session_state.current_turn = (st.session_state.current_turn + 1) % len(st.session_state.players)

                    for player, score in st.session_state.scores.items():
                        if score <= 0:
                            st.session_state.game_over = True
                    st.rerun()

                else:
                    st.session_state.scores[current_player] -= 10
                    if not is_valid:
                        st.error("❌ Invalid Word")
                    elif not is_unused:
                        st.error("❌ Word Already Used")
                    else:
                        target_letter = st.session_state.last_word[-1].upper()
                        st.error(f"❌ Word must start with '{target_letter}'")

    elif st.session_state.game_started and st.session_state.game_over:
        winner = max(st.session_state.scores, key=st.session_state.scores.get)
        st.success(f"🏆 Winner is {winner}")
        st.subheader("Final Scores")
        for player, score in st.session_state.scores.items():
            st.metric(player, score)
        if st.button("🔄 Reset Game"):
            reset_game(selected_category, players)
    else:
        st.info("👈 Configure the game and start playing")

with right_col:
    st.subheader("📜 Live Word Stream")
    history_container = st.container(height=500)
    with history_container:
        if not st.session_state.match_history:
            st.info("No words played yet")
        else:
            for player, word in reversed(st.session_state.match_history):
                if word == "PASS":
                    st.warning(f"⏭ {player} passed")
                elif player == "Computer":
                    st.error(f"🤖 {player} : {word.upper()}")
                else:
                    st.success(f"👤 {player} : {word.upper()}")