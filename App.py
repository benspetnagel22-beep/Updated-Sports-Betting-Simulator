# sports_app.py
import streamlit as st
import pandas as pd
import requests

# --- Team logos (add more as needed) ---
TEAM_LOGOS = {
    "KC":"https://a.espncdn.com/i/teamlogos/nfl/500/kc.png",
    "BUF":"https://a.espncdn.com/i/teamlogos/nfl/500/buf.png",
    "NE":"https://a.espncdn.com/i/teamlogos/nfl/500/ne.png",
    "MIA":"https://a.espncdn.com/i/teamlogos/nfl/500/mia.png",
    "LAL":"https://a.espncdn.com/i/teamlogos/nba/500/lal.png",
    "GSW":"https://a.espncdn.com/i/teamlogos/nba/500/gs.png",
    "BKN":"https://a.espncdn.com/i/teamlogos/nba/500/bkn.png",
    "MIL":"https://a.espncdn.com/i/teamlogos/nba/500/mil.png",
    "NYY":"https://a.espncdn.com/i/teamlogos/mlb/500/nyy.png",
    "BOS":"https://a.espncdn.com/i/teamlogos/mlb/500/bos.png",
    "LAD":"https://a.espncdn.com/i/teamlogos/mlb/500/lad.png",
    "SF":"https://a.espncdn.com/i/teamlogos/mlb/500/sf.png"
}

# --- Placeholder games (for demo purposes) ---
def fetch_games(sport):
    if sport == "NFL":
        return [{"home":"KC","away":"BUF","time":"7:00PM"},{"home":"NE","away":"MIA","time":"8:20PM"}]
    if sport == "NBA":
        return [{"home":"LAL","away":"GSW","time":"7:30PM"},{"home":"BKN","away":"MIL","time":"8:00PM"}]
    if sport == "MLB":
        return [{"home":"NYY","away":"BOS","time":"1:05PM"},{"home":"LAD","away":"SF","time":"4:10PM"}]
    if sport == "CFB":
        return [{"home":"Alabama","away":"LSU","time":"3:30PM"},{"home":"Ohio State","away":"Michigan","time":"7:00PM"}]
    return []

# --- Fetch odds from specific sportsbooks ---
def fetch_odds_from_books(sport_key, api_key):
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        "apiKey": api_key,
        "regions": "us",
        "markets": "h2h,spreads,totals,player_props",
        "oddsFormat": "american"
    }
    response = requests.get(url, params=params)
    data = response.json() if response.status_code==200 else []
    
    allowed_books = ["FanDuel", "DraftKings", "Bet365", "BetMGM"]
    filtered_games = []
    for game in data:
        game_copy = game.copy()
        game_copy["bookmakers"] = [b for b in game["bookmakers"] if b["title"] in allowed_books]
        if game_copy["bookmakers"]:
            filtered_games.append(game_copy)
    return filtered_games

# --- Placeholder best bets ---
def fetch_bets(sport, game):
    data = [
        {"type":"Player Prop","player":"Star Player","prop":"Points/Passing Yards","line":25,"odds":1.9,"reason":"Consistent performer","EV":0.5},
        {"type":"Game Prop","player":"Team Total","prop":"Points Over","line":50.5,"odds":1.85,"reason":"High scoring matchup","EV":0.4}
    ]
    return pd.DataFrame(data)

# --- EV color styling ---
def style_ev(df):
    def color(val):
        if val > 0: return 'background-color: lightgreen'
        elif val < 0: return 'background-color: #ff9999'
        else: return ''
    return df.style.applymap(lambda v: color(v) if isinstance(v,float) else '')

# --- Streamlit App ---
st.set_page_config(page_title="Sports Betting AI Simulator", layout="wide")
st.title("🏆 Sports Betting AI Simulator 🏆")

# --- Home Page ---
if 'page' not in st.session_state:
    st.session_state['page'] = 'home'

if st.session_state['page'] == 'home':
    st.markdown("### Select a sport:")
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    with col1:
        if st.button("NFL 🏈"): 
            st.session_state['sport'] = 'NFL'; st.session_state['page']='games'; st.experimental_rerun()
    with col2:
        if st.button("NBA 🏀"): 
            st.session_state['sport'] = 'NBA'; st.session_state['page']='games'; st.experimental_rerun()
    with col3:
        if st.button("MLB ⚾️"): 
            st.session_state['sport'] = 'MLB'; st.session_state['page']='games'; st.experimental_rerun()
    with col4:
        if st.button("CFB 🏟"): 
            st.session_state['sport'] = 'CFB'; st.session_state['page']='games'; st.experimental_rerun()

# --- Games Page ---
elif st.session_state['page'] == 'games':
    sport = st.session_state['sport']
    st.header(f"{sport} Games Today")
    games = fetch_games(sport)
    cols = st.columns(2)
    for idx, g in enumerate(games):
        col = cols[idx % 2]
        home = g['home']; away = g['away']; time = g['time']
        home_logo = TEAM_LOGOS.get(home,""); away_logo = TEAM_LOGOS.get(away,"")
        with col:
            st.markdown(f"""
            <div style='border:1px solid #ddd; padding:10px; border-radius:10px; text-align:center; margin-bottom:10px;'>
            <h3>{away} @ {home}</h3><p>{time}</p>
            <div style='display:flex; justify-content:space-around; align-items:center;'>
            <img src='{away_logo}' width='50'>
            <img src='{home_logo}' width='50'>
            </div></div>""", unsafe_allow_html=True)
            if st.button(f"See Bets for {away} @ {home}", key=home+away):
                st.session_state['game'] = f"{away} @ {home}"
                st.session_state['page']='bets'
                st.experimental_rerun()

# --- Bets Page ---
elif st.session_state['page'] == 'bets':
    sport = st.session_state['sport']
    game = st.session_state['game']
    st.header(f"💰 Best Bets for {game}")
    
    # Display placeholder bets (replace with real API later)
    bets_df = fetch_bets(sport, game)
    st.dataframe(style_ev(bets_df), use_container_width=True)
    
    # Go back button
    if st.button("⬅ Back to Games"):
        st.session_state['page'] = 'games'
        st.experimental_rerun()
