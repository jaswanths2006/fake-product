from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from database.db_connection import get_db_connection
from config import Config
from utils.preprocess import clean_text

def check_duplicate_review(new_review_text, product_id):
    """
    Compares a new review text against all existing reviews for a specific product.
    Returns (is_duplicate_bool, similarity_score_float, matching_review_snippet).
    """
    if not new_review_text or len(new_review_text.strip()) < 10:
        return False, 0.0, ""
        
    conn = get_db_connection()
    # Fetch all active reviews for this product
    rows = conn.execute(
        "SELECT review_text FROM reviews WHERE product_id = ? AND status != 'deleted'", 
        (product_id,)
    ).fetchall()
    conn.close()
    
    existing_texts = [row['review_text'] for row in rows]
    
    if not existing_texts:
        return False, 0.0, ""
        
    # Clean the reviews
    cleaned_new = clean_text(new_review_text)
    cleaned_existing = [clean_text(text) for text in existing_texts]
    
    # Filter empty items after preprocessing
    valid_existing = [text for text in cleaned_existing if len(text.strip()) > 0]
    
    if not valid_existing or not cleaned_new.strip():
        return False, 0.0, ""
        
    try:
        # Create TF-IDF representation
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(valid_existing + [cleaned_new])
        
        # Calculate similarity
        new_vec = tfidf_matrix[-1]
        existing_vecs = tfidf_matrix[:-1]
        
        similarities = cosine_similarity(new_vec, existing_vecs)[0]
        
        max_idx = similarities.argmax()
        max_similarity = float(similarities[max_idx])
        
        if max_similarity >= Config.DUPLICATE_THRESHOLD:
            # Map index back to original text list
            # Since index aligns with valid_existing, let's find the original text corresponding to it
            matched_text = ""
            current_valid_idx = 0
            for idx, text in enumerate(cleaned_existing):
                if len(text.strip()) > 0:
                    if current_valid_idx == max_idx:
                        matched_text = existing_texts[idx]
                        break
                    current_valid_idx += 1
            
            snippet = matched_text[:60] + "..." if len(matched_text) > 60 else matched_text
            return True, max_similarity, snippet
            
        return False, max_similarity, ""
    except Exception as e:
        print(f"Error checking review similarity: {e}")
        return False, 0.0, ""
