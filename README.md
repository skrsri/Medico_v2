# 🩺 MediChat AI — Medical RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that answers medical questions using only the content of a medical reference PDF. Built with LangChain, FAISS, HuggingFace embeddings, Groq-hosted Llama, and a Flask web UI, with a full CI/CD pipeline (Docker → Jenkins → Trivy → AWS ECR → AWS App Runner).

> ⚠️ **Disclaimer:** This project is for learning and demonstration. It is not a substitute for professional medical advice, diagnosis, or treatment.

---

## ✨ Features

- **Grounded answers**: responses are generated only from the context retrieved from your PDF
- **Semantic search**: PDF chunks embedded with `sentence-transformers/all-MiniLM-L6-v2` and stored in a local FAISS index
- **Fast LLM inference** via Groq (Llama 3.1)
- **Modern chat UI**: responsive Flask interface with chat bubbles, suggestion chips, and a typing indicator
- **Structured logging and custom exceptions** for easier debugging
- **CI/CD ready**: Dockerfile, Jenkins pipeline, Trivy security scan, AWS ECR push, and App Runner deployment

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Build["Build step (run once)"]
        A[PDF in data/] --> B[Chunk with LangChain]
        B --> C[HuggingFace Embeddings]
        C --> D[(FAISS vectorstore)]
    end

    subgraph Serve["Serve step (Flask app)"]
        U[User question] --> R[Retriever]
        D --> R
        R --> P[Prompt + context]
        P --> L[Groq LLM]
        L --> ANS[Answer in chat UI]
    end
```

The project runs in two separate steps:

1. **Build**: `data_loader.py` reads the PDF, splits it into chunks, embeds them, and saves the FAISS index to `vectorstore/`.
2. **Serve**: the Flask app loads that index, retrieves the most relevant chunk for each question, and asks the LLM to answer from it.

---

## 🧰 Tech Stack

| Layer | Tools |
|---|---|
| Orchestration | LangChain |
| Embeddings | HuggingFace `all-MiniLM-L6-v2` |
| Vector DB | FAISS (CPU) |
| LLM | Groq (`llama-3.1-8b-instant`) |
| Backend / UI | Flask, HTML/CSS/JS |
| Containerization | Docker |
| CI/CD | Jenkins, Trivy |
| Cloud | AWS ECR, AWS App Runner |

---

## 📁 Project Structure

```
medical-rag-chatbot/
├── app/
│   ├── __init__.py
│   ├── application.py            # Flask entrypoint
│   ├── common/
│   │   ├── logger.py             # Logging setup
│   │   └── custom_exception.py   # Detailed error wrapper
│   ├── config/
│   │   └── config.py             # Paths, chunk sizes, model settings
│   ├── components/
│   │   ├── pdf_loader.py         # Load PDFs and create chunks
│   │   ├── embeddings.py         # Embedding model
│   │   ├── vector_store.py       # Build / load FAISS index
│   │   ├── llm.py                # Groq LLM loader
│   │   ├── retriever.py          # RetrievalQA chain + prompt
│   │   └── data_loader.py        # Build-step script
│   └── templates/
│       └── index.html            # Chat UI
├── custom_jenkins/
│   └── Dockerfile                # Jenkins with Docker-in-Docker
├── data/                         # Put your PDF(s) here
├── vectorstore/                  # Generated FAISS index (git-ignored)
├── logs/                         # Generated logs (git-ignored)
├── Dockerfile                    # App container
├── Jenkinsfile                   # CI/CD pipeline
├── requirements.txt
├── setup.py
└── .env                          # Secrets (git-ignored)
```

---

## 🚀 Getting Started (Local)

### Prerequisites
- Python 3.10+
- A free [Groq API key](https://console.groq.com)
- A medical PDF to use as the knowledge base

### 1. Clone and enter the project
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -e .
```

### 4. Configure environment variables
Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Add your PDF
Copy a PDF into the `data/` folder.

### 6. Build the vector store (run once)
```bash
python -m app.components.data_loader
```

### 7. Run the app
```bash
python -m app.application
```
Open **http://localhost:5000** and start asking questions.

---

## 🐳 Run with Docker

```bash
docker build -t medical-rag-chatbot .
docker run -p 5000:5000 --env-file .env medical-rag-chatbot
```

Make sure `vectorstore/` has been built before building the image, since the app loads it at runtime.

---

## 🔁 CI/CD Pipeline

```
GitHub push → Jenkins → Docker build → Trivy scan → Push to AWS ECR → Deploy to AWS App Runner
```

The `Jenkinsfile` defines three stages:

1. **Clone GitHub Repo**: pulls the latest code using the `github-token` credential
2. **Build, Scan, and Push**: builds the image, scans it with Trivy (HIGH/CRITICAL), and pushes it to ECR using the `aws-token` credential
3. **Deploy to AWS App Runner**: triggers a redeploy of the App Runner service

**One-time setup:**
- Run Jenkins from `custom_jenkins/Dockerfile` (Docker-in-Docker)
- Install Trivy and the AWS CLI inside the Jenkins container
- Create an IAM user with ECR and App Runner permissions
- Create the ECR repository and the App Runner service manually
- Set `GROQ_API_KEY` as an environment variable on the App Runner service

> 💰 ECR and App Runner incur AWS charges while running. Pause or delete resources when you are not using them.

---

## ⚙️ Configuration

Key settings live in `app/config/config.py`:

| Setting | Default | Purpose |
|---|---|---|
| `DATA_PATH` | `data/` | Folder scanned for PDFs |
| `DB_FAISS_PATH` | `vectorstore/db_faiss` | Where the index is saved |
| `CHUNK_SIZE` | `500` | Characters per chunk |
| `CHUNK_OVERLAP` | `50` | Overlap between chunks |

The Groq model name is set in `app/components/llm.py`.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `Vector store not present or empty` | Run `python -m app.components.data_loader` first |
| `ModuleNotFoundError: No module named 'app'` | Run `pip install -e .` and use the venv interpreter |
| Groq `401` / auth error | Check `GROQ_API_KEY` in `.env` |
| Groq `429` error | Free-tier rate limit; wait and retry |
| Port 5000 already in use | Change the port in `app/application.py` |

---

## 🔮 Future Improvements

- Cache the QA chain at startup instead of rebuilding it per request
- Return source citations (page numbers) with each answer
- Increase retrieval `k` and add reranking for better answers
- Stream responses token by token
- Add automated tests and a GitHub Actions workflow

---

## 📄 License

MIT License (add a `LICENSE` file to your repo, or change this line).

---

## 🙌 Acknowledgements

- [LangChain](https://www.langchain.com/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Hugging Face](https://huggingface.co/)
- [Groq](https://groq.com/)
