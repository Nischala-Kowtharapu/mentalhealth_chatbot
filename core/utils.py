# core/utils.py

import os
import re
import json
import random
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Crisis hotline database
CRISIS_HOTLINES = {
    "india": "Aasra Helpline: +91 9820466726 (24/7)",
    "usa": "988 Suicide & Crisis Lifeline",
    "uk": "Samaritans: 116 123",
    "canada": "1-833-456-4566",
    "australia": "Lifeline: 13 11 14",
    "philippines": "Hopeline: (02) 804-4673",
    "unknown": "Please call your local emergency number immediately."
}

def detect_country(msg):
    msg = msg.lower()
    for c in CRISIS_HOTLINES:
        if c in msg:
            return c
    return None

# Crisis keyword scanner
CRISIS_KEYWORDS = [
    "kill myself", "suicide", "end my life",
    "hurt myself", "i want to die", "i'm going to hurt myself",
    "self harm", "self-harm"
]

# Generate response using Groq Llama-3.1
def generate_ai_reply(user_message, history):
    """
    history = list of dictionaries: { "role": "user" | "assistant", "content": "..."}
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a warm, supportive mental health companion. "
                "You are NOT a doctor and do not give medical or legal advice. "
                "Focus on empathy, grounding techniques, guided exercises, and emotional support. "
                "When users express serious harm intentions, advise calling emergency services. "
                "Keep responses short but meaningful."
            )
        }
    ]

    # Add last 10 messages to preserve context
    for m in history[-10:]:
        messages.append(m)

    # Append latest user message
    messages.append({"role": "user", "content": user_message})

    # Call Groq
    response = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=messages,
        temperature=0.7,
        max_tokens=300
    )

    return response.choices[0].message["content"]

# Main function chatbot view will call
def get_chatbot_reply(user_message, history):
    msg = user_message.lower()

    # Crisis detection
    if any(k in msg for k in CRISIS_KEYWORDS):
        country = detect_country(msg)
        hotline = CRISIS_HOTLINES.get(country, CRISIS_HOTLINES["unknown"])

        return (
            f"I'm really sorry you're feeling this way. "
            f"If you are in immediate danger, please call your local emergency number.\n\n"
            f"Here is a hotline for your region:\n{hotline}",
            "crisis"
        )

    # Normal AI response
    ai_reply = generate_ai_reply(user_message, history)
    return ai_reply, "normal"
