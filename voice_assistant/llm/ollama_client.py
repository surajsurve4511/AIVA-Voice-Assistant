import json
import logging
import ollama
from typing import Dict, Any, List, Optional
from config import OLLAMA_MODEL

logger = logging.getLogger(__name__)

class OllamaClient:
        def __init__(self):
            """Initialize Ollama client"""
            self.model = OLLAMA_MODEL
            # ensure the model is downloaded locally
            ollama.pull(self.model)               # :contentReference[oaicite:1]{index=1}
            logger.info(f"Ollama client initialized with model: {self.model}")  

            
        
        def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.7) -> str:
            #"""Generate a response from the Ollama model"""
            #url = f"{self.base_url}/api/generate"
        
            #payload = {
            #    "model": self.model,
            #    "prompt": prompt,
            #    "temperature": temperature,
            #    "stream": False
            #}
        
            #if system_prompt:
            #    payload["system"] = system_prompt
            
            #try:
            #    with httpx.Client(timeout=60.0) as client:
            #        response = client.post(url, json=payload)
            #        response.raise_for_status()
            #        data = response.json()
            #        return data.get("response", "")
            #except httpx.HTTPError as e:
            #    logger.error(f"HTTP error when calling Ollama API: {str(e)}")
            #    return f"Error: Could not generate response from Ollama ({str(e)})"
            #except Exception as e:
            #    logger.error(f"Error when calling Ollama API: {str(e)}")
            #    return f"Error: Could not generate response from Ollama ({str(e)})"
            """Generate a response from the Ollama model"""
            try:
                # Generate response using Ollama
                response = ollama.chat(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt or ""},
                        {"role": "user", "content": prompt}
                    ],
                    #temperature=temperature,
                    stream=False
                )
                return response.message["content"]

            except Exception as e:
                logger.error(f"Error generating response from Ollama: {str(e)}")
                return f"Error: Could not generate response from Ollama ({str(e)})"
    
        def process_query(self, user_query: str, knowledge_manager, hinted_filename: Optional[str] = None, return_sources: bool = False):
            """Process a user query with context from the knowledge base.
            If return_sources is True, returns a tuple (response, sources).
            """
            try:
                print(user_query)

                # Try to detect a direct filename reference to bias retrieval
                import re
                filename_match = re.search(r"([\w\-\.]+\.(txt|md|pdf|docx|py|js|html|css))", user_query, re.IGNORECASE)
                inferred_filename = filename_match.group(1).lower() if filename_match else None
                if hinted_filename:
                    inferred_filename = hinted_filename.lower()

                # Retrieve relevant context from knowledge base (wider top_k) with optional filename hint
                relevant_docs = knowledge_manager.query(user_query, top_k=8, filename_hint=inferred_filename)
                print("Knowledge extracetd..!!")

                # If a filename is mentioned, prioritize chunks from that file
                if inferred_filename:
                    prioritized = [doc for doc in relevant_docs if inferred_filename in doc.get("source", "").lower()]
                    if prioritized:
                        relevant_docs = prioritized

                # Build prompt with context, delimited and with grounding instructions
                context = "\n\n---\n".join(
                    [f"Source: {doc.get('source','')}\n{doc['content']}" for doc in relevant_docs]
                )
                print("Built a compiled prompt...!!!")

                system_prompt = (
                    "You are a helpful assistant."
                    " When context is provided, you must answer strictly from that context."
                    " If the context is insufficient, reply with 'I don't have enough information in the knowledge base yet.'"
                    " Only propose scripts or commands if the user explicitly asks to execute or automate something."
                )

                if context:
                    prompt = (
                        "Answer the user's question using ONLY the following context between <context> tags.\n"
                        "If the question mentions a filename, summarize or answer specifically about that file.\n\n"
                        f"<context>\n{context}\n</context>\n\n"
                        f"Question: {user_query}\n"
                    )
                else:
                    prompt = user_query

                print("Going forward to take response form ollama...!!!")
                response = self.generate(prompt, system_prompt=system_prompt)
                if return_sources:
                    sources = []
                    for doc in relevant_docs:
                        src = doc.get("source")
                        if src and src not in sources:
                            sources.append(src)
                    return response, sources
                return response

            except Exception as e:
                logger.error(f"Error processing query: {str(e)}")
                return f"I encountered an error processing your request: {str(e)}"
    
        def embed_text(self, text: str) -> List[float]:
            """Generate embeddings using Ollama Python client"""
            try:
                resp = ollama.embed(
                    model=self.model,
                    input=text
                )  # :contentReference[oaicite:0]{index=0}
                return resp.get("embeddings", [])
            except Exception as e:
                logger.error(f"Error generating embedding: {str(e)}")
                return []