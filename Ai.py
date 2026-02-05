import streamlit as sl
from google import genai
from google.genai import types
from config import GEMINI_API_KEY
import io

client = genai.Client(api_key = GEMINI_API_KEY)

def generate_response(prompt : str, temperature: float=0.3)->str:
    try:
        contents=[types.Content(role="user",parts=[types.Part.from_text(text=prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)
        response = client.models.generate_content(model="gemini-3-flash-preview", contents = contents, config = config_params)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"
    
def setup_ui():
    sl.set_page_config(page_title="AI Teaching Assistant", layout="centered")
    sl.title("AI Teaching Assistant")
    sl.write("Welcome you can ask me any question from various topics.")

    if "history" not in sl.session_state:
        sl.session_state.history = []

    col_clear, col_export = sl.columns([1, 2])
    with col_clear:

        if sl.button("Clear Conversation"):
            sl.session_state.history = []
            sl.experimental_rerun()

    with col_export:

        if sl.session_state.history:
            export_text = ""
            for idx, qa in enumerate(sl.session_state.history, start=1):
                export_text += f"Q{idx}: {qa['question']}\n"

                export_text += f"A{idx}: {qa['answer']}\n\n"

        bio = io.BytesIO()
        bio.write(export_text.encode("utf-8"))
        bio.seek(0)

        sl.download_button(
                label="Export Chat History",
                data=bio,
                file_name="AI_Teaching_Assistant_Conversation.txt",
                mime="text/plain",
            )
    user_input = sl.text_input("Enter your question here:")
    if sl.button("Ask"):
        if user_input.strip():

            with sl.spinner("Generating AI response..."):

                response = generate_response(user_input.strip())
            sl.session_state.history.append({"question": user_input.strip(), "answer": response})
        else:

            sl.warning("Please enter a question before clicking Ask.")

    sl.markdown("### Conversation History")

    sl.markdown( 
        """
        <style>

        .history-box {
            max-height: 400px;
            overflow-y: auto;
            border: 1px solid #666;
            padding: 12px;
            background-color: #f9f9f9;
            border-radius: 6px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        .question {
            font-weight: 600;
            color: #0a6ebd;
            margin-top: 12px;
            margin-bottom: 4px;
        }

        .answer {
            margin-bottom: 16px;
            white-space: pre-wrap;
            color: #333;
        }
        </style>
        """,
        unsafe_allow_html=True,)

    history_html='<div class="history-box"'
    for idx,qa in enumerate(sl.session_state.history, start = 1):
        q=qa["question"]
        a=qa["answer"]
        history_html+=f'<div class="question">Q{idx}: {q} </div>'
        history_html+=f'<div class="answer">A{idx}: {q} </div>'
    history_html+='</div>'

    sl.markdown(history_html,unsafe_allow_html=True)

if __name__ == "__main__":
    setup_ui()