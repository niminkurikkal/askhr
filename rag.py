# rag.py - Load HR policies into ChromaDB and search by meaning

import chromadb
import os

# Create a ChromaDB client that saves data to disk
client = chromadb.PersistentClient(path="./chroma_store")

# Create (or load) a collection called "hr_policies"
collection = client.get_or_create_collection(name="hr_policies")

def load_policies():
    """Load all .txt files from the data folder into ChromaDB."""
    data_folder = "./data"
    files = os.listdir(data_folder)
    
    documents = []
    ids = []
    
    for filename in files:
        if filename.endswith(".txt"):
            filepath = os.path.join(data_folder, filename)
            with open(filepath, "r") as f:
                content = f.read()
            documents.append(content)
            ids.append(filename)  # use filename as the unique ID
    
    # Add to ChromaDB (skip if already loaded)
    existing = collection.get()
    if len(existing["ids"]) == 0:
        collection.add(documents=documents, ids=ids)
        print(f"✅ Loaded {len(documents)} policy documents into ChromaDB.")
    else:
        print(f"✅ Policies already loaded ({len(existing['ids'])} documents).")

def search_policy(query, n_results=2):
    """Search for the most relevant policy for a given question."""
    results = collection.query(query_texts=[query], n_results=n_results)
    documents = results["documents"][0]
    return "\n\n---\n\n".join(documents)

# Test it when run directly
if __name__ == "__main__":
    load_policies()
    
    print("\n🔍 Test Search: 'how many days off do I get?'")
    result = search_policy("how many days off do I get?")
    print(result[:500])  # print first 500 chars