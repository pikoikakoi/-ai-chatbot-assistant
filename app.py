import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types


#load api key
load_dotenv(
    dotenv_path=os.path.join(os.path.dirname(__file__), ".env"),
    override=True
)

api_key = os.getenv("GEMINI_API_KEY")


#configure streamlit page
st.set_page_config(
    page_title="AI Chatbot Assistant", 
    page_icon=":robot_face:", 
    layout="wide"
    )
st.title("AI Chatbot Assistant")
st.caption("Your personal AI-powered assistant.")

#check api key
if not api_key:
    st.error("API key is missing. Please set the GEMINI_API_KEY environment variable.")
    st.stop()

#connect to the Gemini API
client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTIONS = """
Kamu adalah AI Chatbot Assistant yang ramah membantu.

Tugasmu:
1. menjawab pertanyaan pengguna dengan jelas dan ringkas.
2. memberikan saran dan solusi untuk masalah yang dihadapi pengguna.
3. memberikan informasi tambahan yang relevan jika diperlukan.
4. Jika tidak mengetahui jawaban, katakan dengan jujur dan tawarkan untuk mencari informasi lebih lanjut.
"""

#initialize session state for chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

#sidebar settings
with st.sidebar:
    st.header("Settings")
    st.write("Chat with your AI assistant. Type your message below and press Enter to send.")

    if st.button("Clear Chat History" , use_container_width=True):
        st.session_state.chat_history = []
        st.success("Chat history cleared.")

    st.divider()
    st.caption("Developed by Ryvo. Powered by Google Gemini API.")
    st.caption("Built with python and Streamlit.")

#display chat history
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

#user input
user_prompt = st.chat_input("Type your message here...")

if user_prompt:
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Generating response..."):
            try:
                chat_history = []

                for message in st.session_state.chat_history:
                    role = (
                        "model"
                        if message["role"] == "assistant"
                        else "user"
                    )

                    chat_history.append({
                        "role": role,
                        "parts": [{"text": message["content"]}]
                    })

                response = client.models.generate_content(
                     model=MODEL_NAME,
                    contents=chat_history,
                    config=types.GenerateContentConfig(
                     system_instruction=SYSTEM_INSTRUCTIONS,
                     max_output_tokens=500
    )
)

                assistant_response = response.text

                if not assistant_response:
                    assistant_response = (
                        "Maaf, AI belum menghasilkan jawaban. Coba lagi."
                    )

                st.markdown(assistant_response)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": assistant_response
                })

            except Exception as error:
                st.error(f"Terjadi kesalahan: {error}")
