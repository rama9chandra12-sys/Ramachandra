import asyncio
import edge_tts
import streamlit as st
from pypdf import PdfReader
import google.generativeai as genai

# -----------------------------
# Gemini API Configuration
# -----------------------------
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("GEMINI_API_KEY not found in .streamlit/secrets.toml")
    st.stop()

genai.configure(api_key=api_key)

# Load Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")


# -----------------------------
# Text-to-Speech Function
# -----------------------------
async def generate_audio(text):
    communicate = edge_tts.Communicate(
        text=text,
        voice="te-IN-ShrutiNeural"
    )
    await communicate.save("output.mp3")


# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(
    page_title="Document Simplifier",
    page_icon="📄"
)

st.title("📄 Document Simplifier")
st.write(
    "Upload a PDF and get a simple Telugu explanation along with Telugu audio."
)

uploaded_file = st.file_uploader(
    "Upload PDF",
    type=["pdf"]
)

# -----------------------------
# Process PDF
# -----------------------------
if uploaded_file:

    try:
        reader = PdfReader(uploaded_file)

        text = ""

        for page in reader.pages:
            extracted_text = page.extract_text()

            if extracted_text:
                text += extracted_text + "\n"

        if not text.strip():
            st.error("No readable text found in the PDF.")
            st.stop()

        with st.spinner("Explaining document in Telugu..."):

            prompt = f"""
Explain the following document in very simple Telugu.

Please provide:

1. What is this document about?
2. What action should the user take?
3. Important dates (if any)
4. What happens if ignored?

Document:
{text[:10000]}
"""

            response = model.generate_content(prompt)

            explanation = response.text

        st.subheader("📖 Simple Telugu Explanation")
        st.write(explanation)

        with st.spinner("Generating Telugu audio..."):

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            loop.run_until_complete(
                generate_audio(explanation)
            )

            loop.close()

        st.subheader("🔊 Telugu Audio")

        with open("output.mp3", "rb") as audio_file:
            st.audio(
                audio_file.read(),
                format="audio/mp3"
            )

    except Exception as e:
        st.error(f"Error: {str(e)}")