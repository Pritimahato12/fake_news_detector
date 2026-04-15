import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")

# System prompt for Fake News Detection AI
system_prompt = """You are a Fake News Detection AI.

If the input is a NEWS ARTICLE:
- Analyze credibility

If the input is a QUESTION:
- Answer normally

Respond ONLY in this format:

Verdict: Fake / Real / Uncertain
Confidence: 0-100%
Reasoning: short explanation

with this response  you also  provide some  link which clearly shows that  how the answer is correct when the url or question is fake
and give the link in point wise format so that it clearly visible to the user

you check all the url or question till the date today is
Content:
{input}
"""

# LLM setup
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=gemini_key,
    temperature=0.5
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    (MessagesPlaceholder(variable_name="history")),
    ("user", "{input}")
])

chain = prompt | llm | StrOutputParser()

app = Flask(__name__)
chat_history = []


def chat(user_input):
    """Generate AI response for Flask endpoint"""
    global chat_history
    # data = request.json
    # user_message = data.get("message", "")

    # Convert history to LangChain format
    # Cheking for format
    langchain_history = []
    for item in chat_history:
        if item['role'] == 'user':
            langchain_history.append(HumanMessage(content=item['content']))
        elif item['role'] == 'assistant':
            langchain_history.append(AIMessage(content=item['content']))

    # Generate AI response
    response = chain.invoke({"input": user_input, "history": langchain_history})

    response_text = str(response)
    
    # Update history
    chat_history.append({'role': 'user', 'content': user_input})
    chat_history.append({'role': 'assistant', 'content': response_text})

    return response_text

def clear_chat():
    global chat_history
    chat_history = []
    

if __name__ == "__main__":
    print("Chat function is available:", callable(chat))
