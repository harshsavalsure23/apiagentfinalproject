import streamlit as st
import requests
import datetime
from deepface import DeepFace
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase

# ---------------- CONFIG ----------------
CLIENT_ID = "b7a339c6"
st.set_page_config(page_title="Mood Music AI 🎵", layout="wide")

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
/* Body background gradient */
body {
    background: linear-gradient(180deg, #fff7f0 0%, #ffe6d1 100%);
}

/* Header styling */
h1 {
    font-family: 'Helvetica Neue', sans-serif;
    font-weight: bold;
    letter-spacing: 1px;
}

/* Info boxes / mood info */
.stInfo {
    background-color: #fff3e6 !important;
    border-left: 5px solid #FF5733;
    padding: 15px;
    border-radius: 8px;
    box-shadow: 1px 1px 6px rgba(0,0,0,0.08);
}

/* Buttons hover effect */
button:hover {
    transform: scale(1.05);
    transition: all 0.2s ease-in-out;
    cursor: pointer;
}

/* Floating history cards */
div[style*="border-left:6px solid #FF5733"] {
    transition: transform 0.2s;
}
div[style*="border-left:6px solid #FF5733"]:hover {
    transform: translateX(5px);
    box-shadow: 3px 3px 10px rgba(0,0,0,0.2);
}

/* Subheaders for tracks */
h2, h3 {
    color: #FF5733;
}

/* Audio player rounded corners */
audio {
    border-radius: 8px;
}

/* Footer styling */
footer {
    text-align: center;
    color: #888888;
    font-size: 14px;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("<h1 style='text-align: center; color: #FF5733;'>🎶 Mood Music AI 🎶</h1>", unsafe_allow_html=True)
st.markdown("""
<p style='text-align: center; font-size:18px;'>
Welcome to <b>Mood Music AI</b>, a unique web app connecting your emotions and music.  
Choose your mood manually (with emojis) or let AI detect it through your webcam.  
Explore royalty-free tracks that match your emotional state instantly.
</p>
""", unsafe_allow_html=True)
st.markdown("---")

# ---------------- MOODS ----------------
moods = {
    "😃 Happy": "Feel the uplifting and joyful beats that brighten your day and make you smile.",
    "😢 Sad": "Slow, emotional tunes to help you reflect, relax, or just embrace the moment.",
    "⚡ Energetic": "Fast-paced, lively music to energize and motivate you instantly.",
    "🧘 Calm": "Soft and peaceful melodies for focus, relaxation, and inner peace.",
    "😴 Sleepy": "Gentle and soothing tracks to help you wind down and prepare for rest.",
    "😡 Angry": "Intense rhythms to release tension and channel your anger safely.",
    "😤 Frustrated": "Grooves that help reset your mind and calm your frustration.",
    "❤️ Romantic": "Heartwarming songs perfect for love and cozy moments.",
    "🎯 Focused": "Instrumental or minimal tracks to sharpen concentration and productivity.",
    "🎉 Excited": "High-energy tunes to match your excitement and celebratory moments."
}

# Map only the text part for API
mood_mapping = {k: k.split(' ', 1)[1] for k in moods.keys()}

emotion_to_mood = {
    "happy": "Happy",
    "sad": "Sad",
    "angry": "Angry",
    "neutral": "Calm",
    "fear": "Frustrated",
    "surprise": "Excited",
    "disgust": "Frustrated"
}

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []
if "selected_mood" not in st.session_state:
    st.session_state.selected_mood = None

# ---------------- WEBCAM MOOD DETECTION ----------------
st.markdown("## 📷 Detect Your Mood with Webcam")
st.write("Activate your webcam and let AI detect your emotion automatically. It will map your facial expression to a music mood.")

class EmotionProcessor(VideoProcessorBase):
    def __init__(self):
        self.last_mood = None
    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        try:
            analysis = DeepFace.analyze(img, actions=['emotion'], enforce_detection=False)
            emotion = analysis[0]['dominant_emotion'].lower()
            if emotion in emotion_to_mood:
                self.last_mood = emotion_to_mood[emotion]
        except:
            pass
        return frame

webrtc_ctx = webrtc_streamer(
    key="emotion-detection",
    video_processor_factory=EmotionProcessor,
    media_stream_constraints={"video": True, "audio": False},
    async_processing=True,
)

if webrtc_ctx and webrtc_ctx.video_processor:
    detected_mood = webrtc_ctx.video_processor.last_mood
    if detected_mood:
        st.success(f"😊 AI detected your mood as: **{detected_mood}**")
        st.session_state.selected_mood = detected_mood

# ---------------- MANUAL MOOD SELECTION ----------------
st.markdown("## 🎛️ Or Select Your Mood Manually")
manual_mood = st.selectbox("Pick your mood (with emoji):", list(moods.keys()))
st.info(moods[manual_mood])

# ---------------- FETCH SONGS FUNCTION ----------------
def fetch_and_display_songs(mood_to_use):
    api_mood = mood_mapping[mood_to_use]
    url = f"https://api.jamendo.com/v3.0/tracks/?client_id={CLIENT_ID}&format=json&limit=8&fuzzytags={api_mood.lower()}"
    response = requests.get(url).json()

    if response.get("results"):
        st.success(f"🎵 Showing songs for **{api_mood}** mood")
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.history.append((api_mood, timestamp))

        for track in response["results"]:
            with st.container():
                cols = st.columns([1, 3])
                with cols[0]:
                    if track.get("image"):
                        st.image(track["image"], width=120)
                with cols[1]:
                    st.subheader(track["name"])
                    st.write(f"👤 Artist: {track['artist_name']}")
                    st.write(f"📀 Album: {track['album_name']}")
                    st.audio(track["audio"], format="audio/mp3")
                st.markdown("---")
    else:
        st.warning("⚠️ No songs found for this mood. Try another mood!")

# ---------------- BUTTONS ----------------
col1, col2 = st.columns(2)
with col1:
    if st.button("🎶 Fetch Songs from Webcam Mood"):
        if st.session_state.selected_mood:
            fetch_and_display_songs(st.session_state.selected_mood)
        else:
            st.warning("No webcam mood detected yet. Please look at the camera.")
with col2:
    if st.button("🔍 Fetch Songs from Manual Mood"):
        fetch_and_display_songs(manual_mood)

# ---------------- FLOATING HISTORY ----------------
st.markdown("<h2 style='margin-top:50px;'>🕒 Mood History</h2>", unsafe_allow_html=True)
for mood, time in reversed(st.session_state.history[-10:]):
    st.markdown(f"""
    <div style="
        position: relative;
        padding:15px;
        margin:10px 0;
        border-left:6px solid #FF5733;
        background:#fdf2e9;
        border-radius:8px;
        box-shadow:2px 2px 6px rgba(0,0,0,0.1);
        color:black;
    ">
        <b>{mood}</b> mood explored at <i>{time}</i>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ---------------- FEATURES & ABOUT ----------------
st.markdown("## ✨ Features & About Mood Music AI")
st.write("""
Mood Music AI connects your emotions with music in a fun, intuitive interface.
You can let AI detect your mood through the webcam, or manually select your mood (with emojis) for full control.  
Jamendo tracks are curated to match your vibe, and your mood history is tracked for reference.

**Core Features:**  
- 🎨 Polished, interactive UI with smooth scrolling and gradient backgrounds  
- 📷 Real-time face emotion detection via webcam  
- 🎛️ Manual mood selection with emojis  
- 🎵 Stream royalty-free tracks from Jamendo API  
- 🕒 Floating history panel with padded cards, shadows, and black text  
- 💡 Rich, descriptive text guiding the user experience  
""")

# ---------------- FOOTER ----------------
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: grey;'>© 2025 Mood Music AI | Built with ❤️ using Streamlit, Jamendo API & DeepFace</p>", unsafe_allow_html=True)
