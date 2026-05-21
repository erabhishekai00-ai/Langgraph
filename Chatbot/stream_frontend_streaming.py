import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

# configuration for thread based memory
CONFIG = {'configurable': {'thread_id': 'thread-1'}}

# Initialize session state for the message history
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# Display Existing messages in the session state
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

# Input from the user
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message to the session state
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})

    # Display user message in the chat interface
    with st.chat_message('user'):
        st.markdown(user_input)

    # Generate and stream response from the chatbot
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            )
        )

    # Store AI response in the session state
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})