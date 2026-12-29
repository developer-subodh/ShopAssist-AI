from app.services.document_loader import load_documents, chunk_documents

documents = load_documents()
chunks = chunk_documents(documents)

print(f"Documents loaded: {len(documents)}")
print(f"Chunks created: {len(chunks)}")

if chunks:
    print("\nFirst chunk:")
    print("Source:", chunks[0]["source"])
    print("Text:", chunks[0]["text"][:300])
else:
    print("No chunks were created.")