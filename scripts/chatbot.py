"""Streamlit chatbot UI using a fine-tuned OpenAI model.

This script is intended to be launched with `streamlit run`. If executed
directly with `python chatbot.py` it will print a helpful message and exit
to avoid the repeated "missing ScriptRunContext" warnings.

Requires: openai==2.14.0, streamlit
"""
from openai import OpenAI
import os
import sys
import logging

# Silence noisy Streamlit runtime warnings when the script is executed
# directly with `python chatbot.py`. We'll set the Streamlit logger to ERROR
# before attempting to import any Streamlit internals.
logging.getLogger("streamlit").setLevel(logging.ERROR)
logging.getLogger("streamlit.runtime.scriptrunner_utils").setLevel(logging.ERROR)


def _running_with_streamlit() -> bool:
    """Return True if running inside a Streamlit script run context.

    This avoids executing Streamlit-dependent code when the script is run
    directly with `python chatbot.py`.
    """
    try:
        # Import the Streamlit script-run helper and check the context
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        return get_script_run_ctx() is not None
    except Exception:
        return False


if not _running_with_streamlit():
    print("This script is a Streamlit app and must be run with the Streamlit runner.")
    print("Run it like:")
    print("  streamlit run .\\scripts\\chatbot.py")
    sys.exit(0)


import streamlit as st

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Load fine-tuned model ID
data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
model_id_file = os.path.join(data_dir, "fine_tuned_model_id.txt")
if not os.path.isfile(model_id_file):
    st.error(f"Fine-tuned model ID file not found: {model_id_file}")
    st.stop()
with open(model_id_file, "r") as f:
    fine_tuned_model = f.read().strip()


st.title("Banking Customer Support Chatbot")
st.write("Ask me anything about your banking needs!")


if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful banking assistant."}
    ]


def _extract_assistant_message(response):
    """Best-effort extraction of assistant text from the client response.

    Handles both attribute-style and dict-style responses.
    """
    try:
        # choice may be attribute-style or dict-style
        choice = response.choices[0] if hasattr(response, 'choices') else (response['choices'][0] if isinstance(response, dict) else None)
        if choice is None:
            return str(response)

        # message can be an object with .content or a dict
        msg = getattr(choice, 'message', None) if hasattr(choice, 'message') else (choice.get('message') if isinstance(choice, dict) else None)
        if msg is None:
            return str(response)

        # try attribute access first
        content = getattr(msg, 'content', None)
        if content:
            return content

        # try dict access
        if isinstance(msg, dict):
            return msg.get('content') or str(response)

        # fallback to stringification of the message
        return str(msg)
    except Exception:
        return str(response)


def get_response(user_input: str) -> str:
    st.session_state.messages.append({"role": "user", "content": user_input})
    # Create a chat completion with the fine-tuned model
    resp = client.chat.completions.create(model=fine_tuned_model, messages=st.session_state.messages)
    assistant_message = _extract_assistant_message(resp)
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})
    return assistant_message


# Render conversation using Streamlit chat components when available
if hasattr(st, "chat_message") and hasattr(st, "chat_input"):
    # render past messages
    for msg in st.session_state.messages:
        role = msg.get("role")
        content = msg.get("content")
        # skip system messages from the visible chat
        if role == "system":
            continue
        with st.chat_message(role):
            st.write(content)

    # chat_input handles the input box and submit behavior
    user_input = st.chat_input(placeholder="Type your message...")
    if user_input:
        # display user's message immediately
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)

        # get assistant response and display
        assistant_response = get_response(user_input)
        with st.chat_message("assistant"):
            st.write(assistant_response)
else:
    # Fallback to the older form UI for Streamlit versions without chat components
    # Display the conversation
    for msg in st.session_state.messages:
        role = msg.get("role")
        content = msg.get("content")
        if role == "user":
            st.markdown(f"**You:** {content}")
        elif role == "assistant":
            st.markdown(f"**Assistant:** {content}")
        else:
            # system message is not displayed in the chat UI
            pass

    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input("You:")
        submit = st.form_submit_button("Send")

        if submit and user_input:
            assistant_response = get_response(user_input)
            st.markdown(f"**Assistant:** {assistant_response}")
