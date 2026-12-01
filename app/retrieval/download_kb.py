from sentence_transformers import SentenceTransformer

# Download and save the entire model to a local folder
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
model.save("local_model")
print("Model permanently saved to local_model directory!")
