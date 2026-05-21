import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import AIMessage, HumanMessage
import uuid


#================================== Utility Functions ==================================

def generate_thread_id():
    """
    Generate a unique thread ID for each conversation thread.
    This can be used to maintain separate conversation contexts in the chatbot.
    """
    return str(uuid.uuid4())


def reset_chat():
    """
    Reset the chat by clearing the session state and generating a new thread ID.
    This allows users to start a new conversation thread with the chatbot.
    """
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    """
    Add a new thread ID to the session state.
    This function can be used to keep track of multiple conversation threads if needed.
    """
    if thread_id not in st.session_state['chat_thread']:
        st.session_state['chat_thread'].append(thread_id)

def load_conversation(thread_id):
    """
    Load the conversation history for a given thread ID.
    This function can be used to retrieve past messages for a specific conversation thread.
    """
    # Implement logic to load conversation history based on thread_id
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

#================================== SESSION SETUP ==================================
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_thread' not in st.session_state:
    st.session_state['chat_thread'] = []

add_thread(st.session_state['thread_id'])


#================================== SIDEBAR UI ==================================

st.sidebar.title("LangGraph Chatbot")

if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header("Conversation Threads")
for thread in st.session_state['chat_thread'][::-1]:  # Display threads in reverse order
    if st.sidebar.button(str(thread), key=thread):
        st.session_state['thread_id'] = thread
        message = load_conversation(thread)

        tmp_messages = []
        for msg in message:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            tmp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = tmp_messages


#================================== MAIN CHAT INTERFACE ==================================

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

    #configure the chatbot to use the current thread ID for maintaining conversation context
    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}
    
    # Generate and stream response from the chatbot
    with st.chat_message('assistant'):
        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            ):
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content

        ai_message = st.write_stream(ai_only_stream())

    #add the AI response to the session state
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
