from app.services.vector_store import (
    create_vector_store,
    search_knowledge_base
)

# Create FAISS vector store
index, chunks = create_vector_store()

print("Vector Store Created Successfully!")
print("Total vectors:", index.ntotal)

# Test policy retrieval
question = "How many days do I have to return a product?"

results = search_knowledge_base(
    question=question,
    index=index,
    chunks=chunks,
    top_k=3
)

print("\nUser Question:", question)

for i, result in enumerate(results, start=1):
    print(f"\nResult {i}")
    print("Source:", result["source"])
    print("Similarity Score:", round(result["score"], 4))
    print("Text:", result["text"][:400])