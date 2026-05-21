from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated, Literal
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages

load_dotenv()


llm = ChatOpenAI()

class ChatState(TypedDict):

    """
    State defination for the chatbot.
    message: List of converation messages with add_message reducer
    """

    messages : Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    """
    Main chat node that processes messages and generates response.
     
    Args:
        State : Current state conatining message History.
    Returns:
        Updated state with new response message.
    
    """
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}

#intialize checkpointer to save the state of the chatbot in memory
checkpointer = InMemorySaver()

#build the graph

graph = StateGraph(ChatState)
graph.add_node("chat", chat_node)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)


#compile the checkpointer
chatbot = graph.compile(checkpointer = checkpointer)