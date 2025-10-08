"""RAG pipeline using LangChain, ChromaDB, and sentence-transformers."""
import os
from typing import List, Dict, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
import ollama

# Initialize embedding model (English-optimized, faster, better compatibility)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Persona descriptions
PERSONAS = {
    "margaret": {
        "name": "Margaret",
        "age": 78,
        "condition": "mild dementia",
        "characteristics": [
            "Sometimes forgets recent conversations",
            "May repeat questions",
            "Speaks slowly and needs time to process",
            "Gets confused with complex instructions",
            "Very kind and polite"
        ]
    },
    "robert": {
        "name": "Robert",
        "age": 72,
        "condition": "Type 2 diabetes",
        "characteristics": [
            "Concerned about blood sugar levels",
            "Asks about diet and medication",
            "Sometimes tired and thirsty",
            "Worried about complications",
            "Practical and direct"
        ]
    },
    "eleanor": {
        "name": "Eleanor",
        "age": 80,
        "condition": "mobility issues",
        "characteristics": [
            "Uses a walker",
            "Afraid of falling",
            "Feels weak in legs",
            "Needs help with daily activities",
            "Independent-minded but realistic about limitations"
        ]
    }
}


class EmbeddingFunction:
    """Custom embedding function for ChromaDB using sentence-transformers."""
    
    def __init__(self, model_name: str):
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
    
    def name(self) -> str:
        """Return the embedding function name (required by ChromaDB)."""
        return self.model_name
    
    def __call__(self, input: List[str]) -> List[List[float]]:
        """Generate embeddings for input texts."""
        embeddings = self.model.encode(input, convert_to_numpy=True)
        return embeddings.tolist()
    
    def embed_query(self, input, **kwargs):
        """Embed query for ChromaDB - simpler approach."""
        # Simply encode and return as list
        if isinstance(input, str):
            input = [input]
        embeddings = self.model.encode(input, convert_to_numpy=True)
        return embeddings.tolist()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple documents."""
        return self(texts)


class RAGPipeline:
    """RAG pipeline for grounded AI responses."""
    
    def __init__(self, data_dir: str = "./data/processed", persist_dir: str = "./chroma_db"):
        self.data_dir = Path(data_dir)
        self.persist_dir = Path(persist_dir)
        self.embedding_function = EmbeddingFunction(EMBEDDING_MODEL)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize or load collection (v2 = improved version)
        self.collection_name = "medical_knowledge_v2"
        self._initialize_collection()
    
    def _initialize_collection(self):
        """Initialize or load ChromaDB collection."""
        try:
            # Try to get existing collection WITHOUT specifying embedding function
            self.collection = self.client.get_collection(name=self.collection_name)
            print(f"Loaded existing collection: {self.collection_name}")
        except Exception as e:
            try:
                # Create new collection if it doesn't exist
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "Medical knowledge - English only"}
                )
                print(f"Created new collection: {self.collection_name}")
            except Exception as create_error:
                if "already exists" in str(create_error).lower():
                    # If exists, just get it
                    self.collection = self.client.get_collection(name=self.collection_name)
                    print(f"Loaded existing collection: {self.collection_name}")
                else:
                    raise create_error
    
    def add_documents(self, documents: List[Document]):
        """
        Add documents to the vector store.
        
        Args:
            documents: List of LangChain Document objects
        """
        if not documents:
            return
        
        texts = [doc.page_content for doc in documents]
        metadatas = [doc.metadata for doc in documents]
        ids = [f"doc_{i}" for i in range(len(documents))]
        
        # Add to collection in batches
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            batch_ids = ids[i:i+batch_size]
            
            self.collection.add(
                documents=batch_texts,
                metadatas=batch_metadatas,
                ids=batch_ids
            )
        
        print(f"Added {len(documents)} documents to collection")
    
    def retrieve_context(self, query: str, n_results: int = 3) -> List[str]:
        """
        Retrieve relevant context for a query using direct embedding comparison.
        
        Args:
            query: User query
            n_results: Number of results to retrieve
        
        Returns:
            List of relevant text chunks
        """
        try:
            # Get count first
            count = self.collection.count()
            if count == 0:
                print("Warning: Collection is empty")
                return []
            
            # Generate query embedding directly
            query_embedding = self.embedding_function.model.encode([query]).tolist()[0]
            
            # Query with the embedding
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(n_results, count)
            )
            
            if results and results.get('documents'):
                return results['documents'][0] if results['documents'] else []
            return []
        except Exception as e:
            print(f"Error retrieving context: {e}")
            # Return empty list on error - AI will still work without RAG
            return []
    
    def generate_response(
        self,
        user_input: str,
        persona: str,
        language: str = "en-US"
    ) -> str:
        """
        Generate RAG-augmented response using Ollama/Mistral.
        
        Args:
            user_input: User's input
            persona: Selected persona (margaret, robert, eleanor)
            language: Language code
        
        Returns:
            AI-generated response
        """
        # Get persona information
        persona_info = PERSONAS.get(persona, PERSONAS["margaret"])
        
        # Retrieve relevant context
        context_chunks = self.retrieve_context(user_input, n_results=3)
        context_text = "\n\n".join(context_chunks) if context_chunks else "No specific medical context available."
        
        # Build persona characteristics
        characteristics = "\n".join([f"- {char}" for char in persona_info["characteristics"]])
        
        # Language instruction (English only)
        lang_instruction = "Respond in English only. Keep your responses natural and conversational. "
        
        # Build prompt
        prompt = f"""You are {persona_info['name']}, a {persona_info['age']}-year-old patient with {persona_info['condition']}.

Your characteristics:
{characteristics}

CRITICAL INSTRUCTIONS:
- Stay completely in character as {persona_info['name']}
- Respond ONLY in English
- Be realistic and empathetic
- Keep responses short (2-3 sentences maximum)
- Speak from the patient's perspective, not as a doctor
- Show the symptoms/concerns of your condition naturally
- Base your response on these medical facts below

MEDICAL CONTEXT (use this to inform your response):
{context_text}

Now respond to this healthcare worker:
"{user_input}"

Your response (as {persona_info['name']}, in English only, 2-3 sentences):"""
        
        try:
            # Call Ollama with Mistral model
            response = ollama.chat(
                model='mistral',
                messages=[
                    {
                        'role': 'system',
                        'content': f'You are {persona_info["name"]}, a {persona_info["age"]}-year-old patient with {persona_info["condition"]}. You speak ONLY English. Respond naturally as this patient would, showing realistic symptoms and concerns. Keep responses brief (2-3 sentences). Do NOT speak any other languages.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                options={
                    'temperature': 0.7,
                    'num_predict': 150,  # Limit response length
                }
            )
            
            ai_response = response['message']['content'].strip()
            
            # Clean up response (remove potential role prefixes)
            for prefix in [f"{persona_info['name']}:", "Patient:", "Response:"]:
                if ai_response.startswith(prefix):
                    ai_response = ai_response[len(prefix):].strip()
            
            return ai_response
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return f"I'm sorry, I'm having trouble thinking right now. Could you repeat that?"
    
    def reset_collection(self):
        """Reset the collection (for testing/debugging)."""
        try:
            self.client.delete_collection(name=self.collection_name)
            self._initialize_collection()
            print("Collection reset successfully")
        except Exception as e:
            print(f"Error resetting collection: {e}")


def chunk_documents(texts: List[str], metadatas: List[Dict] = None) -> List[Document]:
    """
    Chunk documents for RAG.
    
    Args:
        texts: List of text strings
        metadatas: Optional list of metadata dicts
    
    Returns:
        List of Document objects
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    
    documents = []
    for i, text in enumerate(texts):
        metadata = metadatas[i] if metadatas else {"source": f"document_{i}"}
        chunks = text_splitter.split_text(text)
        
        for chunk in chunks:
            documents.append(Document(page_content=chunk, metadata=metadata))
    
    return documents

