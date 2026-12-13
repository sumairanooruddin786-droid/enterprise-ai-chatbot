# 🛍️ ShopEase AI: Enterprise Customer Support Chatbot

An AI assistant that answers customer questions for an online store, built with FastAPI and the Groq API.

**Live demo:** https://enterprise-ai-chatbot-gamma.vercel.app

## 📌 Business Problem
Companies receive thousands of customer queries daily. This chatbot answers common questions instantly and passes unknown cases to human support.

## ✨ Features
- AI chat with streaming replies
- Conversation memory for the current chat session
- Professional persona with company policies, so answers stay accurate
- Quick question buttons and new chat
- Handles empty messages, missing or wrong API key, rate limits and network errors
- API key kept in `.env`, never in the code
- Responsive design

## 📸 Screenshots
![Home](screenshots/home.png)
![Chat](screenshots/chat.png)

## 🛠️ Tech Stack
Python, FastAPI, Groq API, python-dotenv, HTML, CSS, JavaScript, Vercel

## 📁 Structure
    enterprise-ai-chatbot/
    ├── app.py
    ├── requirements.txt
    ├── .env.example
    ├── templates/index.html
    ├── static/style.css
    ├── static/script.js
    └── screenshots/

## 🚀 Installation
    git clone https://github.com/YOUR_USERNAME/enterprise-ai-chatbot.git
    cd enterprise-ai-chatbot
    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env         # Mac/Linux: cp, then add your Groq key
    uvicorn app:app --reload

Open http://127.0.0.1:8000

## ☁️ Deploy on Vercel
Import the repository on vercel.com/new, add `GROQ_API_KEY` under Environment Variables and click Deploy.

## ⚙️ How It Works
1. The browser sends the new message with the recent chat history.
2. FastAPI validates it and adds the system prompt.
3. Groq generates the reply, which is streamed to the browser.

## ⚠️ Limitations
ShopEase is a demo company. The bot cannot access real orders. The public API has no login or rate limiting.

## 👩‍💻 Author
Sumaira
