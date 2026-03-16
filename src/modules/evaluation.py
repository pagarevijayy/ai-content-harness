from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer


# Caption quality - Use ROUGE / semantic similarity to evaluate the generated captions against reference captions.
def caption_similarity(reference, generated):

    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform([reference, generated])

    sim = cosine_similarity(vectors[0:1], vectors[1:2])

    return sim[0][0]