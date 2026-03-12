import streamlit as st
import requests
from bs4 import BeautifulSoup

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="NewsFlash ⚡", page_icon="⚡", layout="centered")

# ── Supported sources ─────────────────────────────────────────────────────────
SOURCES = {
    "BBC News": {
        "url": "https://www.bbc.com/news",
        "tag": "h3",
        "class": None,
    },
    "Reuters": {
        "url": "https://www.reuters.com",
        "tag": "a",
        "class": "text__text__1FZLe",
    },
    "Hacker News": {
        "url": "https://news.ycombinator.com",
        "tag": "span",
        "class": "titleline",
    },
    "NPR News": {
        "url": "https://www.npr.org/sections/news/",
        "tag": "h2",
        "class": None,
    },
    "The Guardian": {
        "url": "https://www.theguardian.com/us-news",
        "tag": "h3",
        "class": None,
    },
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_headlines(source_name: str, top_n: int = 5) -> list[str]:
    """Fetch and return the top N headlines from the chosen source."""
    cfg = SOURCES[source_name]
    try:
        resp = requests.get(cfg["url"], headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        return [f"❌ Network error: {e}"]

    soup = BeautifulSoup(resp.text, "html.parser")

    if cfg["class"]:
        elements = soup.find_all(cfg["tag"], class_=cfg["class"])
    else:
        elements = soup.find_all(cfg["tag"])

    headlines = []
    seen = set()
    for el in elements:
        text = el.get_text(strip=True)
        # Skip blanks, duplicates, and very short strings
        if text and text not in seen and len(text) > 20:
            seen.add(text)
            headlines.append(text)
        if len(headlines) == top_n:
            break

    return headlines if headlines else ["⚠️ No headlines found — site layout may have changed."]


# ── UI ────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <h1 style='text-align:center; letter-spacing:2px;'>⚡ NewsFlash</h1>
    <p style='text-align:center; color:gray; margin-top:-10px;'>
        Instant top headlines from around the web
    </p>
    <hr>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])
with col1:
    source = st.selectbox("📰 Choose a news source", list(SOURCES.keys()))
with col2:
    top_n = st.slider("# of headlines", min_value=3, max_value=10, value=5)

if st.button("⚡ Fetch Headlines", use_container_width=True, type="primary"):
    with st.spinner(f"Scraping {source}…"):
        headlines = scrape_headlines(source, top_n)

    st.markdown(f"### Top {len(headlines)} headlines from **{source}**")
    st.markdown(f"🔗 Source: [{SOURCES[source]['url']}]({SOURCES[source]['url']})")
    st.divider()

    for i, headline in enumerate(headlines, 1):
        st.markdown(
            f"""
            <div style='
                background:#1e1e2e;
                border-left: 4px solid #f59e0b;
                border-radius: 6px;
                padding: 12px 16px;
                margin-bottom: 10px;
                color: #f1f5f9;
                font-size: 15px;
            '>
                <span style='color:#f59e0b; font-weight:bold; margin-right:8px;'>#{i}</span>
                {headline}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.success(f"✅ Fetched {len(headlines)} headlines successfully!")

st.markdown(
    "<p style='text-align:center; color:#555; font-size:12px; margin-top:40px;'>"
    "NewsFlash ⚡ — built with Streamlit & BeautifulSoup"
    "</p>",
    unsafe_allow_html=True,
)
