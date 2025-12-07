# Agentic Customer Support System (Gemini 2.5 Pro)

## 🚀 Overview
This project implements an **advanced Agentic AI customer support system** powered by **Google Gemini 2.5 Pro**.  
It uses a **multi-agent architecture** with explicit planning, tool usage, retrieval-augmented generation (RAG), and session memory.

The system is designed to simulate *real-world customer support workflows* using AI agents that collaborate and call tools dynamically.

---

## 🧠 Key Features

### ✅ Multi-Agent System
Includes the following agents:

#### **1. Planner Agent**
- Uses Gemini 2.5 flash to generate a **JSON task plan**
- Identifies which tools to call:
  - FAQ search
  - Order lookup
  - Response generation

#### **2. FAQ Agent**
- Uses **Sentence-Transformers embeddings**  
- Performs **vector search with FAISS**
- Retrieves relevant policy/FAQ information

#### **3. Order/CRM Agent**
- Queries a mock CRM service  
- Retrieves order status, delivery estimates, etc.

#### **4. Response Agent**
- Synthesizes final answers using Gemini 2.5 Pro  
- Combines information from tools + conversation history  
- Writes polite, concise, customer‑facing responses  

---

## 📚 Technology Stack

| Component | Technology |
|----------|------------|
| LLM | Google Gemini 2.5 Pro |
| Vector Search | FAISS |
| Embeddings | SentenceTransformers (MiniLM) |
| API Framework | FastAPI |
| Runtime | Python 3.11 |
| Memory | In‑memory conversational history |

---

## 🗂 Project Structure

```
agentic-support-gemini/
├─ app/
│  ├─ agents/
│  │  ├─ planner_agent.py
│  │  ├─ faq_agent.py
│  │  ├─ order_agent.py
│  │  ├─ response_agent.py
│  │  └─ orchestrator.py
│  ├─ tools/
│  │  ├─ knowledge_base.py
│  │  └─ mock_crm_tool.py
│  ├─ core/
│  │  ├─ config.py
│  │  └─ llm_client.py
│  ├─ api/
│  │  └─ main.py
│  └─ __init__.py
├─ data/
│  └─ faqs.json
├─ requirements.txt
└─ README.md
```

---

## 🔧 How It Works

### 1️⃣ User sends a message  
Example:  
> “What is the refund policy for my order ORD123?”

### 2️⃣ Planner Agent creates a JSON plan  
Example:

```json
[
  {"action": "search_kb", "params": {"query": "refund policy"}},
  {"action": "check_order", "params": {"order_id": "ORD123"}},
  {"action": "answer", "params": {}}
]
```

### 3️⃣ Orchestrator executes the plan  
- FAQ Agent retrieves policies  
- Order Agent fetches order status  

### 4️⃣ Response Agent writes final answer  
Uses Gemini to combine everything into a human-quality message.

---

## 🧪 Running the Project (Local)

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Export your Gemini API key
```
export GEMINI_API_KEY="your_key_here"
```

### 3. Start FastAPI server
```
uvicorn app.api.main:app --reload
```

### 4. Test API
```
curl -X POST "http://localhost:8000/chat"   -H "Content-Type: application/json"   -d '{"message": "Hi, what is the refund policy?", "session_id": "test123"}'
```

---

## 🌟 Why This Project Is Interview‑Ready

This project demonstrates strong proficiency in:

- Agentic AI (planning + tool use)
- Gemini 2.5 Pro prompting
- RAG architecture  
- Building real AI workflows  
- FastAPI production patterns  
- Embeddings & vector search  
- Multi-step reasoning with structured control  

You can confidently discuss:

- **Why planning agents are important**
- **How tool calling works**
- **How you built the RAG pipeline**
- **How agents collaborate**
- **How to extend with more tools (billing, returns, etc.)**

---

## 📄 License
MIT License – feel free to use, modify, or extend this project.

---

## 🤝 Contributing
Pull requests are welcome!  
If you'd like to add new tools or agents, create an issue first.

---

## 📬 Contact
For any questions, reach out via GitHub or email.
