"""Create lightweight local text vectors without PyTorch or model downloads."""

from functools import lru_cache

from sklearn.feature_extraction.text import HashingVectorizer


class LocalTextEmbeddings:
    """Stable word and character n-gram vectors for local passage search."""

    def __init__(self):
        self.vectorizer = HashingVectorizer(
            n_features=2048,
            alternate_sign=False,
            norm="l2",
            ngram_range=(1, 2),
            analyzer="word",
            token_pattern=r"(?u)\b\w+\b",
            stop_words="english",
        )

    def embed_documents(self, texts):
        matrix = self.vectorizer.transform(texts)
        return matrix.toarray().tolist()

    def embed_query(self, text):
        return self.embed_documents([text])[0]


@lru_cache(maxsize=1)
def get_embeddings():
    return LocalTextEmbeddings()
