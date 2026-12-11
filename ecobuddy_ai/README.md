---
title: EcoBuddy AI
emoji: 🌿
colorFrom: green
colorTo: blue
sdk: streamlit
app_file: app.py
pinned: false
---

# EcoBuddy AI 🌿

A practical sustainability chatbot built with **LangChain**, **Gemini**, and **Streamlit**.

## Features

- A focused system prompt for practical sustainability guidance.
- Session-based conversation memory using LangChain message objects.
- Token-by-token response streaming with LangChain `.stream()` and Streamlit `st.write_stream()`.
- New Conversation button to clear the current session.
- Arabic and English responses.
- Safe handling of topics where local recycling rules or hazardous waste procedures vary.

## Setup

1. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.streamlit/secrets.toml` file:

   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   GEMINI_MODEL = "gemini-3.8-flash"
   ```

3. Run the app:

   ```bash
   streamlit run app.py
   ```

Never commit `secrets.toml` or expose your API key in a public repository.

## Memory behavior

Memory is scoped to the active Streamlit session and current conversation. It is not persistent chat history; refreshing or ending the session can reset it.
