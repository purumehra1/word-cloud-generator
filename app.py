import io
import re
import collections

import pandas as pd
import streamlit as st
from wordcloud import WordCloud, STOPWORDS

st.set_page_config(page_title="Word Cloud Generator", page_icon="☁️", layout="wide")

st.title("☁️ Word Cloud Generator")
st.caption("Turn any text into a beautiful word cloud. No API keys, no accounts, fully offline.")

SAMPLE_TEXTS = dict([
    ("Technology & AI", "Artificial intelligence is reshaping the modern world. Machine learning models learn patterns from data, powering recommendation systems, language translation, and computer vision. Neural networks, inspired by the human brain, process information across many layers. Developers build software with algorithms, data structures, and cloud computing. Automation streamlines workflows while robotics transforms manufacturing. Big data analytics reveals hidden insights, and natural language processing lets machines understand human speech. As technology advances, questions of ethics, privacy, and fairness become central. Innovation drives progress, but responsible design ensures that intelligent systems benefit everyone. The future of computing blends creativity, engineering, and curiosity into powerful new tools."),
    ("Nature & Wilderness", "The forest breathes with quiet life. Tall trees stretch toward sunlight while rivers wind through green valleys. Mountains rise above the clouds, their peaks dusted with snow. Birds sing from ancient branches, and wildflowers bloom across open meadows. Oceans pulse with tides, home to whales, coral, and countless fish. Rain nourishes the soil, forests filter the air, and seasons turn in endless rhythm. Wilderness reminds us of our place within a living planet. Protecting nature means safeguarding water, wildlife, and the delicate balance of every ecosystem. In stillness, the wild world offers wonder, beauty, and a deep sense of belonging."),
    ("Motivation & Growth", "Success begins with a single courageous step. Every great achievement starts as a small idea nurtured by persistence and discipline. Challenges are not obstacles but opportunities to grow stronger. When you fall, you learn; when you rise, you improve. Focus on progress, not perfection. Surround yourself with people who inspire you and believe in your potential. Set clear goals, build steady habits, and celebrate small wins along the way. Confidence grows through action, and resilience is forged in difficult moments. Dream boldly, work patiently, and never underestimate the power of consistent effort. Your future is shaped by the choices you make today."),
])

COLORMAPS = ["viridis", "plasma", "inferno", "magma", "cividis", "Spectral", "coolwarm", "tab10", "Set2", "Pastel1", "cool", "spring", "autumn", "winter", "rainbow", "ocean", "twilight", "turbo"]

BG_COLORS = ["white", "black", "#0e1117", "#f6f6f6", "ivory", "navy", "#1a1a2e"]


def tokenize(text, min_len):
    words = re.findall(r"[a-zA-Z']+", text.lower())
    out = []
    for w in words:
        w = w.strip("'")
        if len(w) >= min_len:
            out.append(w)
    return out


def build_frequencies(text, stopwords, min_len):
    tokens = tokenize(text, min_len)
    kept = [w for w in tokens if w not in stopwords]
    return collections.Counter(kept)


st.sidebar.header("1. Choose your text")
source = st.sidebar.radio("Text source", ["Sample text", "Paste your own", "Upload a file"])

text = ""
if source == "Sample text":
    name = st.sidebar.selectbox("Pick a sample", list(SAMPLE_TEXTS.keys()))
    text = SAMPLE_TEXTS[name]
elif source == "Paste your own":
    text = st.sidebar.text_area("Paste text here", height=220, value="")
else:
    up = st.sidebar.file_uploader("Upload a .txt, .md, or .csv file", type=["txt", "md", "csv"])
    if up is not None:
        text = up.read().decode("utf-8", errors="ignore")


st.sidebar.header("2. Appearance")
max_words = st.sidebar.slider("Maximum words", 10, 400, 150, 10)
min_len = st.sidebar.slider("Minimum word length", 1, 8, 3)
colormap = st.sidebar.selectbox("Color theme", COLORMAPS, index=0)
bg_color = st.sidebar.selectbox("Background color", BG_COLORS, index=0)
width = st.sidebar.slider("Width (px)", 400, 1600, 1000, 50)
height = st.sidebar.slider("Height (px)", 200, 1000, 500, 50)
prefer_horizontal = st.sidebar.slider("Horizontal preference", 0.0, 1.0, 0.9, 0.05)
scale = st.sidebar.slider("Render scale (sharpness)", 1, 4, 2)

st.sidebar.header("3. Stopwords")
use_default_stop = st.sidebar.checkbox("Remove common stopwords", value=True)
extra_raw = st.sidebar.text_input("Extra stopwords (comma separated)", value="")

stopwords = set()
if use_default_stop:
    stopwords = set(STOPWORDS)
for token in extra_raw.lower().replace(";", ",").split(","):
    token = token.strip()
    if token:
        stopwords.add(token)

freq = build_frequencies(text, stopwords, min_len)

tab1, tab2, tab3 = st.tabs(["Word Cloud", "Frequency Analysis", "About & Tips"])

with tab1:
    if not text.strip():
        st.info("Add some text from the sidebar to generate a word cloud.")
    elif len(freq) == 0:
        st.warning("No words left after filtering. Lower the minimum word length or remove fewer stopwords.")
    else:
        wc = WordCloud(
            width=width,
            height=height,
            background_color=bg_color,
            colormap=colormap,
            max_words=max_words,
            prefer_horizontal=prefer_horizontal,
            scale=scale,
            stopwords=set(),
            collocations=False,
        )
        wc.generate_from_frequencies(freq)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total words", sum(freq.values()))
        c2.metric("Unique words", len(freq))
        c3.metric("Top word", freq.most_common(1)[0][0])

        st.image(wc.to_array(), use_container_width=True)

        img = wc.to_image()
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        st.download_button("Download PNG", buf.getvalue(), "wordcloud.png", "image/png")

with tab2:
    if len(freq) == 0:
        st.info("No word data yet. Add text in the sidebar to see frequency analysis.")
    else:
        topn = st.slider("How many top words to show", 5, 50, 20)
        common = freq.most_common(topn)
        rows = [[w, c] for w, c in common]
        df = pd.DataFrame(rows, columns=["word", "count"])
        total = sum(freq.values())
        df["share %"] = (df["count"] * 100.0 / total).round(2)

        left, right = st.columns([2, 3])
        with left:
            st.dataframe(df, use_container_width=True, hide_index=True)
        with right:
            st.bar_chart(df.set_index("word")[["count"]])

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download frequencies (CSV)", csv, "word_frequencies.csv", "text/csv")

with tab3:
    st.subheader("What is this?")
    st.markdown("This app turns raw text into a word cloud, where the size of each word reflects how often it appears. It runs fully offline and needs no API keys.")
    st.subheader("How to use it")
    st.markdown("- Pick a text source in the sidebar: a built-in sample, your own pasted text, or an uploaded file.\n- Tune the appearance: colors, size, max words, and sharpness.\n- Remove stopwords (common filler words) for a cleaner result.\n- Download the cloud as a PNG or export frequencies as CSV.")
    st.subheader("Tips for great clouds")
    st.markdown("- More text generally produces richer clouds.\n- Raise the minimum word length to drop short, low-value words.\n- Add domain-specific filler words to the extra stopwords box.\n- Increase render scale for a crisp, high-resolution image.")
    st.caption("Built with Streamlit and the wordcloud library.")
