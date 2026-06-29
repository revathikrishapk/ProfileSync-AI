import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
import numpy as np
from google import genai

app = FastAPI()

# Enable CORS so your extension can safely talk to the localhost backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize local embedding model for M.Sc.-level semantic reranking
# This downloads a tiny 80MB model to your machine locally for lightning-fast matching
print("Loading semantic matching model...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Setup the modern Google GenAI Client
# (Make sure to run 'export GEMINI_API_KEY="your_key"' in your terminal first)
ai_client = genai.Client()

class SyncRequest(BaseModel):
    profile: str
    job_description: str

def compute_cosine_similarity(v1, v2):
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

@app.post("/optimize")
async def optimize_profile(data: SyncRequest):
    # --- STAGE 1: SEMANTIC PARSING & RERANKING ---
    # Chunk raw profile text into sentences/paragraphs roughly
    chunks = [c.strip() for c in data.profile.split('\n') if len(c.strip()) > 20]
    
    if not chunks:
        chunks = ["No detailed profile data extracted from active tab."]

    # Encode the job description and candidate profile components
    job_emb = embedding_model.encode(data.job_description)
    chunk_embs = embedding_model.encode(chunks)

    # Rerank blocks based on custom mathematical similarity scores
    ranked_chunks = []
    for chunk, emb in zip(chunks, chunk_embs):
        score = compute_cosine_similarity(job_emb, emb)
        ranked_chunks.append((score, chunk))
    
    # Extract top 7 most semantically aligned facts to reduce prompt clutter
    ranked_chunks.sort(key=lambda x: x[0], reverse=True)
    dense_context = "\n".join([item[1] for item in ranked_chunks[:7]])

    # --- STAGE 2: TARGETED GENERATION ---
    prompt = f"""
    You are an elite Tech Career Coach. Align this candidate's relevant profile context to the job description.
    
    CRITICAL INPUTS:
    [Relevant Candidate Facts Found via Semantic Reranking]:
    {dense_context}

    [Target Job Description]:
    {data.job_description}

    TASK:
    Generate an ATS-optimized 'Professional Summary' and 3 high-impact, metric-driven resume bullet points tailored to this job based *only* on the provided facts. Output in clean Markdown format. Keep it concise.
    """

    # Call Gemini model
    response = ai_client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )

    return {"optimized_resume": response.text}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)