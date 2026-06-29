# ProfileSync AI 🚀
> A hybrid Chrome Extension and Python ML microservice that uses local semantic reranking to optimize professional profiles and align them with targeted job descriptions in real-time.

---

## 💡 System Architecture & How It Works
Instead of directly feeding raw, noisy web data into a Large Language Model (which causes hallucination and spikes API token costs), ProfileSync AI implements a **Two-Stage Information Retrieval (IR) Pipeline**:

1. **Frontend Extraction:** The Chrome Extension uses the `activeTab` and `scripting` APIs to cleanly pull human-readable text straight from the browser tab's DOM structure.
2. **Stage 1 (Local Semantic Reranking):** The FastAPI backend encodes both the job description and the profile sections into dense 384-dimensional vector spaces using a local `all-MiniLM-L6-v2` transformer model. It computes raw **Cosine Similarity** across the vectors, sorting and extracting only the top 7 most relevant contextual facts.
3. **Stage 2 (Targeted LLM Synthesis):** The heavily compressed, dense context is structured into a defensive prompt layout and dispatched to `gemini-2.5-flash` to output high-impact resume metrics.

---

## 🛠️ Tech Stack
- **Frontend:** JavaScript (Web Extensions API), HTML5, CSS3
- **Backend:** Python, FastAPI, Uvicorn, NumPy
- **Machine Learning / AI:** Sentence-Transformers (PyTorch backend), Google GenAI SDK

---

## 🚀 Local Installation & Setup

### 1. Backend Setup
1. Clone this repository:
   ```bash
   git clone [https://github.com/yourusername/profilesync-ai.git](https://github.com/yourusername/profilesync-ai.git)
   cd profilesync-ai/backend
