# 📘 AI Handbook Generator

> **Transform any PDF into a comprehensive 20,000+ word handbook using AI**

An AI-powered chat application that leverages **Grok 4.1**, **LightRAG** (knowledge graph + vector RAG), and the **AgentWrite / LongWriter** technique to generate structured, long-form handbooks from uploaded PDF documents — all through a simple chat interface.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Upload & Indexing** | Upload any text-based PDF — content is extracted, cleaned, and indexed into a knowledge graph |
| 💬 **RAG-Powered Chat** | Ask questions about your document with context-aware answers using hybrid graph + vector search |
| 📖 **Handbook Generation** | Generate structured 20,000+ word handbooks using the AgentWrite pipeline |
| ⚙️ **Configurable Output** | Adjust target word count (5K–40K) and number of sections via UI sliders |
| ⬇️ **Download** | Export your handbook as a Markdown file |
| 💾 **Persistent Storage** | Document metadata, chat history, and handbooks stored in Supabase |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────┐
│              Gradio UI (app.py)              │
│     📄 Upload  │  💬 Chat  │  📖 Handbook    │
└───────┬────────────┬──────────────┬──────────┘
        │            │              │
        ▼            ▼              ▼
  pdf_processor   rag_engine   handbook_generator
   (pdfplumber)   (LightRAG)    (AgentWrite)
        │            │    │         │
        │            ▼    ▼         ▼
        │        Knowledge     Grok 4.1 API
        │        Graph +       (xAI)
        │        Vector DB
        │            │              │
        └────────────┴──────┬───────┘
                            ▼
                         db.py
                    (Supabase / local)
```

### How the AgentWrite Pipeline Works

Standard LLMs can't generate 20,000+ words in one shot. The **AgentWrite / LongWriter** technique solves this by decomposing generation into manageable subtasks:

```
Phase 1: PLANNING                    Phase 2: WRITING                    Phase 3: ASSEMBLY
┌─────────────────┐                  ┌─────────────────┐                 ┌──────────────────┐
│ Analyze PDF     │                  │ For each section:│                 │ Concatenate all  │
│ content         │──▶               │  1. RAG query    │──▶              │ sections         │
│                 │                  │  2. Write w/     │                 │                  │
│ Generate outline│                  │     context      │                 │ Add table of     │
│ with ~25        │                  │  3. Track        │                 │ contents         │
│ sections        │                  │     continuity   │                 │                  │
└─────────────────┘                  └─────────────────┘                 │ Format as        │
                                                                         │ Markdown          │
                                                                         └──────────────────┘
```

Each section retrieves **targeted context from LightRAG** (knowledge graph + vector search), ensuring the handbook content is grounded in the source PDF.

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | [Gradio](https://gradio.app/) | Chat interface with file upload, tabs, and progress tracking |
| **LLM** | [Grok 4.1](https://x.ai/) (xAI) | Planning, section writing, and chat responses |
| **RAG System** | [LightRAG](https://github.com/HKUDS/LightRAG) | Knowledge graph + vector search for contextual retrieval |
| **Embeddings** | OpenAI `text-embedding-3-small` | Document vectorization for semantic search |
| **PDF Processing** | [pdfplumber](https://github.com/jsvine/pdfplumber) | Text extraction from PDF files |
| **Database** | [Supabase](https://supabase.com/) | Document metadata, chat history, and handbook storage |
| **Long-form Generation** | AgentWrite / LongWriter | Divide-and-conquer pipeline for 20K+ word output |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **xAI API key** — from [console.x.ai](https://console.x.ai) (for Grok 4.1)
- **OpenAI API key** — from [platform.openai.com](https://platform.openai.com) (for embeddings)
- **Supabase project** — from [supabase.com](https://supabase.com) (optional, for persistence)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-handbook-generator.git
cd ai-handbook-generator
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your API keys:

```env
# Required
XAI_API_KEY=your-xai-api-key
EMBEDDING_API_KEY=your-openai-api-key

# Optional (for persistent storage)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-service-role-key
```

### 4. Set Up Supabase (Optional)

If you want persistent storage, run this SQL in your Supabase SQL Editor:

<details>
<summary>📋 Click to expand SQL schema</summary>

```sql
CREATE TABLE documents (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  filename TEXT NOT NULL,
  text_content TEXT,
  status TEXT DEFAULT 'processing',
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE chat_history (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  document_id UUID REFERENCES documents(id),
  role TEXT NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE handbooks (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  document_id UUID REFERENCES documents(id),
  title TEXT,
  content TEXT,
  word_count INTEGER,
  created_at TIMESTAMPTZ DEFAULT now()
);
```

</details>

> **Note:** Without Supabase, the app uses in-memory storage — fully functional but data won't persist between restarts.

### 5. Run the Application

```bash
python app.py
```

Open **http://localhost:7860** in your browser.

---

## 📖 Usage Guide

### Step 1: Upload a PDF
Navigate to the **Upload PDF** tab, select a PDF file, and click **Process & Index**. The system will:
- Extract text using pdfplumber
- Build a knowledge graph with LightRAG
- Store document metadata in Supabase

### Step 2: Chat with Your Document
Switch to the **Chat** tab and ask questions about the PDF content. The system uses LightRAG's hybrid search (graph + vector) to provide contextually accurate answers.

### Step 3: Generate a Handbook
Go to the **Generate Handbook** tab:
1. Adjust the **Target Word Count** slider (5,000 – 40,000)
2. Set the **Number of Sections** (5 – 50)
3. Click **Generate Handbook**
4. Watch the progress as each section is written
5. Preview the result and **download as Markdown**

---

## 📁 Project Structure

```
ai-handbook-generator/
├── app.py                  # Gradio UI — upload, chat, handbook tabs
├── config.py               # Centralized configuration from .env
├── pdf_processor.py        # PDF text extraction & cleaning
├── rag_engine.py           # LightRAG wrapper with Grok 4.1
├── db.py                   # Supabase storage (with in-memory fallback)
├── handbook_generator.py   # AgentWrite pipeline for long-form generation
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── .gitignore              # Git exclusions
└── README.md               # This file
```

---

## ⚙️ Configuration Reference

All settings are configurable via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `XAI_API_KEY` | *required* | xAI API key for Grok 4.1 |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | xAI API endpoint |
| `LLM_MODEL` | `grok-4-fast` | LLM model name |
| `EMBEDDING_API_KEY` | *required* | OpenAI key for embeddings |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `EMBEDDING_DIM` | `1536` | Embedding dimensions |
| `SUPABASE_URL` | *(optional)* | Supabase project URL |
| `SUPABASE_KEY` | *(optional)* | Supabase service role key |
| `HANDBOOK_TARGET_WORDS` | `20000` | Default target word count |
| `HANDBOOK_SECTIONS` | `25` | Default number of sections |
| `APP_PORT` | `7860` | Server port |

---

## 📚 Key Concepts

### LightRAG
Unlike traditional RAG systems that rely solely on vector similarity, [LightRAG](https://github.com/HKUDS/LightRAG) extracts **entities and relationships** from documents to construct a knowledge graph. Queries leverage both graph traversal and vector search, providing more accurate and contextually rich retrieval — especially for understanding relationships between concepts.

### AgentWrite / LongWriter Pipeline
The [LongWriter](https://arxiv.org/abs/2408.07055) research paper introduced the AgentWrite technique that breaks long-form writing tasks into subtasks. Each subtask generates 500–1200 words with targeted context, and the outputs are assembled into a coherent document. This allows generating 20,000+ word outputs despite typical LLM output length limitations.

---
<img width="1366" height="768" alt="Screenshot (14)" src="https://github.com/user-attachments/assets/57903100-787c-4914-ab7a-54657c12fa6a" />
<img width="1366" height="768" alt="Screenshot (13)" src="https://github.com/user-attachments/assets/7a99647a-0c63-4a43-825d-68e71ad8be4b" />
<img width="1366" height="768" alt="Screenshot (12)" src="https://github.com/user-attachments/assets/16d5bd63-3551-48a8-82dd-c8c8a468aed4" />

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).


