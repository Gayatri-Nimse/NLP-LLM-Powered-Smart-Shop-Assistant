# 🛒 Shopkeeper AI Chatbot (FastAPI + LLM + NLP + SQLite)

## 🚀 Project Overview
This is an AI-powered shopkeeper chatbot system that allows users to interact with a virtual shop using natural language. The system understands user queries, detects intent using NLP techniques, fetches stock data from SQLite database, and uses LLM (Groq API) for intelligent responses when required.

---

## 🎯 Features
- 🔍 Natural Language understanding (basic NLP using regex + keywords)
- 📦 Product stock checking from SQLite database
- 💰 Price calculation for requested quantity
- 🤖 LLM fallback (Groq API - LLaMA 3 model)
- 🌐 REST API built using FastAPI
- 🎨 Interactive frontend using HTML, CSS, Bootstrap
- ⚡ Real-time chat UI

---

## 🏗️ Tech Stack
- Python
- FastAPI
- SQLite3
- HTML, CSS, JavaScript
- Bootstrap
- Groq LLM API (LLaMA 3)
- Python-dotenv

---

## 📂 Project Structure

inventory-chatbot/
│── main.py
│── database.py
│── models.py
│── stock.db
│── seed_data.py
│── .env
│── requirements.txt
│
├── templates/
│ └── index.html
│
├── static/
│ └── style.css


---

## ⚙️ How It Works

1. User sends message like:
   - "Do you have milk?"
   - "50 pcs rice?"

2. System processes message using:
   - Regex (extract quantity)
   - Keyword-based NLP (detect intent)

3. If product exists:
   - Fetch stock + price from SQLite DB
   - Calculate cost if quantity given

4. If no match:
   - Send request to LLM (Groq API)
   - Return human-like response

---

## ▶️ How to Run Project

### Step 1: Install dependencies
```bash
pip install -r requirements.txt

Step 2: Activate virtual environment
.venv\Scripts\activate

Step 3: Run FastAPI server
uvicorn main:app --reload

Step 4: Open in browser
http://127.0.0.1:8000

🔐 Environment Setup

Create .env file:

GROQ_API_KEY=your_api_key_here

📊 Example Outputs

User: do you have milk?
Bot: Yes, we have milk! Price is ₹60 and stock is 80 units.

User: 3 rice packets
Bot: 3 Rice will cost ₹210. We have 300 in stock.

🧠 Key Learning Outcomes
Built REST API using FastAPI
Implemented basic NLP system
Integrated LLM (Groq API)
Database integration using SQLite
Designed full-stack chatbot system

📌 Future Improvements
Add authentication system
Improve NLP using spaCy / transformer models
Deploy on cloud (Render / AWS)
Add voice chatbot feature

