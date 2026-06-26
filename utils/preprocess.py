import re
import string

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer
    # Lazy initializers
    nltk.data.path.append('/tmp/nltk_data')
except ImportError:
    nltk = None

def clean_text(text):
    if not text:
        return ""
    
    # 1. Lowercase
    text = text.lower()
    
    # 2. Remove punctuation and special characters
    text = re.sub(f"[{re.escape(string.punctuation)}]", "", text)
    text = re.sub(r"\d+", "", text)  # remove digits
    
    # 3. Stopwords and Tokenization / Lemmatization
    if nltk:
        try:
            tokens = word_tokenize(text)
            stop_words = set(stopwords.words('english'))
            lemmatizer = WordNetLemmatizer()
            cleaned_tokens = [
                lemmatizer.lemmatize(word) for word in tokens if word not in stop_words
            ]
            return " ".join(cleaned_tokens)
        except Exception:
            # Fallback simple split and basic filter
            words = text.split()
            basic_stops = {'the', 'a', 'an', 'and', 'but', 'if', 'or', 'because', 'as', 'what', 'which', 'this', 'that', 'these', 'those', 'then', 'just', 'so', 'than', 'such', 'to', 'for', 'with', 'of', 'in', 'on', 'at', 'by', 'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'not'}
            cleaned = [w for w in words if w not in basic_stops]
            return " ".join(cleaned)
    else:
        # Fallback split
        words = text.split()
        basic_stops = {'the', 'a', 'an', 'and', 'but', 'if', 'or', 'because', 'as', 'what', 'which', 'this', 'that', 'these', 'those', 'then', 'just', 'so', 'than', 'such', 'to', 'for', 'with', 'of', 'in', 'on', 'at', 'by', 'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'not'}
        cleaned = [w for w in words if w not in basic_stops]
        return " ".join(cleaned)
