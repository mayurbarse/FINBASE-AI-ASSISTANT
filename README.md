# FinBase AI – Customer Support Assistant

An AI-powered customer support assistant that answers banking and financial queries using Retrieval-Augmented Generation (RAG) over six reference PDF documents.

## 🚀 Live Demo

- **Frontend:** https://finbase-ai-assistant.vercel.app/
- **Backend API:** https://finbase-ai-backend-7gwf.onrender.com
- **API Documentation:** https://finbase-ai-backend-7gwf.onrender.com/docs

## ✨ Features

- Answers banking and financial questions using provided PDF documents.
- Retrieves relevant information using BM25 search.
- Generates grounded responses using Google Gemini.
- Displays source document names and page numbers.
- Provides a conversational React-based interface.
- Uses FastAPI for backend API services.

## 🛠️ Technology Stack

**Backend**
- Python
- FastAPI
- BM25 Information Retrieval
- Google Gemini API
- PyMuPDF
- LangChain Text Splitters

**Frontend**
- React
- Vite
- JavaScript
- CSS
- React Markdown

**Deployment**
- Render – Backend
- Vercel – Frontend
- GitHub – Version Control

## 📚 Knowledge Base

The assistant uses six PDF documents covering:

1. Fixed Deposits and Wealth Products
2. Payments, UPI and Refund Settlement
3. Credit Cards
4. Savings Accounts and Banking Operations
5. Personal Loans
6. KYC, Compliance and Security

The documents are processed into 1,127 text chunks for retrieval.

## 🏗️ Project Structure

```text
FINBASE-AI-ASSISTANT/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── document_loader.py
│   │   │   ├── preprocessing.py
│   │   │   ├── chunking.py
│   │   │   ├── retrieval.py
│   │   │   ├── rag_service.py
│   │   │   └── embedding_store.py
│   │   └── main.py
│   │
│   ├── data/
│   ├── processed/
│   └── vector_store/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── index.html
│
├── tests/
├── requirements.txt
├── render.yaml
├── .gitignore
└── README.md
```

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/mayurbarse/FINBASE-AI-ASSISTANT.git
cd FINBASE-AI-ASSISTANT
```

### 2. Set up the Python environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Replace the placeholder with your own Gemini API key. Never commit your API key.

### 4. Start the backend

From the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 5. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend: http://localhost:5173

## 🔍 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Health check |
| POST | `/api/chat` | Submit a customer question |

### Example Request

```json
{
  "question": "What additional interest rate do senior citizens get on fixed deposits?"
}
```

### Example Response

```json
{
  "question": "What additional interest rate do senior citizens get on fixed deposits?",
  "answer": "Senior citizens aged 60 years and above receive an additional interest rate of 0.50% p.a. across all deposit tenures.",
  "sources": [
    {
      "source": "sample_1.pdf",
      "page": 2,
      "category": "fixed_deposits_wealth"
    }
  ]
}
```

## 🧠 How It Works

1. **Document Loading:** Extracts text from PDF documents using PyMuPDF.
2. **Preprocessing:** Cleans and normalizes extracted text while preserving financial information.
3. **Chunking:** Splits documents into manageable chunks with overlapping context.
4. **Retrieval:** BM25 identifies relevant document chunks based on the user's question.
5. **Generation:** Google Gemini generates an answer using the retrieved context.
6. **Citation:** The backend returns document and page references alongside the answer.
7. **Presentation:** React displays the answer and its source information.

## 🔐 Security

- API keys are stored in environment variables.
- `.env` files are excluded from version control.
- The assistant is instructed to answer using retrieved document context.

## 👨‍💻 Author

Developed as a Python Full Stack Developer assignment.

**GitHub:** https://github.com/mayurbarse/FINBASE-AI-ASSISTANT

**Live Application:** https://finbase-ai-assistant.vercel.app/