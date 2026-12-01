from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json


vectorizer = TfidfVectorizer()

def load_existing_tickets():
    try:
        with open("data/tickets.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    

def check_duplicate(new_message, threshold = 0.7):
    tickets = load_existing_tickets()
    if not tickets:
        return {
            "is_duplicate": False,
            "matched_ticket": None,
            "score": 0
        }
    
    corpus = [ticket["message"] for ticket in tickets]
    corpus.append(new_message)

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(corpus)


    similarity_matrix = cosine_similarity(vectors[-1], vectors[:-1])

    scores = similarity_matrix.flatten()

    best_idx = scores.argmax()
    best_score = scores[best_idx]

    if best_score >= threshold:
        return {
            "is_duplicate": True,
            "matched_ticket": tickets[best_idx],
            "score": best_score
        }
    
    return {
            "is_duplicate": False,
            "matched_ticket": None,
            "score": float(best_score)
        }
            

