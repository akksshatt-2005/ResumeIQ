import re
import string
def convert_to_lowercase(text):

    return text.lower()
text = "I LOVE PYTHON AND MACHINE LEARNING"

print(convert_to_lowercase(text))
def clean_whitespace(text):

    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
def clean_punctuation(text):

    # Remove punctuation at the end of words
    text = re.sub(
        r"(?<=[A-Za-z0-9])[!?,;:]+(?=\s|$)",
        "",
        text
    )

    # Remove decorative punctuation
    text = re.sub(r"[\"'`]", "", text)

    return text
def tokenize_text(text):

    tokens = re.findall(
        r"[A-Za-z0-9]+(?:[.+#-][A-Za-z0-9+#.-]*)*",
        text
    )

    return tokens
text = "Python, SQL, Machine Learning and C++"

print(tokenize_text(text))
STOPWORDS = {
    "is", "the", "a", "an", "and",
    "of", "in", "to", "for", "with",
    "on", "at", "by", "am"
}


def remove_stopwords(tokens):

    filtered_tokens = [
        word for word in tokens
        if word.lower() not in STOPWORDS
    ]

    return filtered_tokens
def preprocess_resume(text):

    # Step 1: Convert to lowercase
    text = convert_to_lowercase(text)

    # Step 2: Clean whitespace
    text = clean_whitespace(text)

    # Step 3: Clean unnecessary punctuation
    text = clean_punctuation(text)

    # Step 4: Tokenize text
    tokens = tokenize_text(text)

    # Step 5: Remove selected stopwords
    tokens = remove_stopwords(tokens)

    # Step 6: Join tokens into clean text
    cleaned_text = " ".join(tokens)

    return cleaned_text