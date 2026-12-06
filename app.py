import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="મારું પર્સનલ AI", page_icon="✨", layout="centered")

# Gemini જેવી સુંદર ડિઝાઇન
st.markdown("""
<style>
.gemini-title {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #4285F4, #9B72CB, #D96570);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 0.2rem;
}
.gemini-sub {
    text-align: center;
    color: #9aa0a6;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}
</style>
<div class="gemini-title">✨ મારું પર્સનલ AI</div>
<div class="gemini-sub">કોડ, વાર્તા, કે એનિમેટેડ વીડિયો આઈડિયા—મને કંઈ પણ પૂછો!</div>
""", unsafe_allow_html=True)

# પાસવર્ડ લોક (Secrets માં APP_PASSWORD મૂકશો તો કામ કરશે)
app_pass = os.environ.get("APP_PASSWORD")
if app_pass:
    if "unlocked" not in st.session_state:
        st.session_state.unlocked = False
    if not st.session_state.unlocked:
        pwd = st.text_input("🔒 પાસવર્ડ નાખો:", type="password")
        if st.button("ખોલો"):
            if pwd == app_pass:
                st.session_state.unlocked = True
                st.rerun()
            else:
                st.error("ખોટો પાસવર્ડ!")
        st.stop()

# Secrets માંથી સુરક્ષિત રીતે Gemini API Key લેવી
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.error("⚠️ મહેરબાની કરીને Streamlit Secrets માં GEMINI_API_KEY મૂકો.")
    st.stop()

client = genai.Client(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# નવી ચેટનું બટન
col1, col2 = st.columns([4, 1])
with col2:
    if st.button("🗑️ નવી ચેટ"):
        st.session_state.messages = []
        st.rerun()

# જૂની વાતચીત બતાવો
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="✨" if msg["role"] == "assistant" else "🧑"):
        st.markdown(msg["content"])

# શરૂઆતમાં રેડીમેડ બટનો
selected_chip = None
if len(st.session_state.messages) == 0:
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🎬 3D વીડિયો સ્ક્રિપ્ટ બનાવો", use_container_width=True):
            selected_chip = "મને એક મજેદાર 3D એનિમેટેડ શોર્ટ વીડિયોની પૂરી સ્ક્રિપ્ટ અને સીન બનાવી આપ."
        if st.button("💻 Python ગેમ કોડ લખો", use_container_width=True):
            selected_chip = "Python માં એક સરળ અને મજેદાર નાની ગેમનો કોડ લખી આપ."
    with c2:
        if st.button("📖 મજેદાર વાર્તા લખો", use_container_width=True):
            selected_chip = "ગુજરાતીમાં એક પ્રેરણાદાયી નાની વાર્તા સંભળાવ."
        if st.button("🤖 નવા AI આઈડિયા આપો", use_container_width=True):
            selected_chip = "મોબાઇલથી ઓનલાઇન કામ કરવાના 5 સરસ AI આઈડિયા બતાવ."

user_prompt = st.chat_input("અહીં કંઈ પણ પૂછો...") or selected_chip

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_prompt)

    contents = []
    for m in st.session_state.messages:
        role = "model" if m["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=m["content"])]))

    def stream_reply():
        response = client.models.generate_content_stream(
            model="gemini-3.8-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction="You are a smart, creative, and friendly personal AI assistant just like Gemini. Always reply clearly in the same language the user uses (Gujarati, Hindi, or English)."
            ),
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text

    with st.chat_message("assistant", avatar="✨"):
        try:
            full_reply = st.write_stream(stream_reply())
            st.session_state.messages.append({"role": "assistant", "content": full_reply})
        except Exception as e:
            st.error(f"⚠️ ભૂલ આવી: {e}")
            st.session_state.messages.pop()
