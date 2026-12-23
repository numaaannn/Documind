"""Create lightweight local text vectors without PyTorch or model downloads."""

import hashlib
import math
import re
from functools import lru_cache

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
    "to", "was", "were", "will", "with",
}
TOKEN_PATTERN = re.compile(r"(?u)\b\w+\b")


class LocalTextEmbeddings:
    """Stable word and character n-gram vectors for local passage search."""

    def __init__(self):
        self.n_features = 2048

    def embed_documents(self, texts):
        return [self._embed(text) for text in texts]

    def embed_query(self, text):
        return self.embed_documents([text])[0]

    def _embed(self, text):
        tokens = [
            token.lower()
            for token in TOKEN_PATTERN.findall(text)
            if token.lower() not in STOP_WORDS
        ]
        features = tokens + [
            f"{tokens[index]} {tokens[index + 1]}"
            for index in range(len(tokens) - 1)
        ]
        vector = [0.0] * self.n_features
        for feature in features:
            digest = hashlib.sha256(feature.encode("utf-8")).digest()
            index = int.from_bytes(digest, "big") % self.n_features
            vector[index] += 1.0
        norm = math.sqrt(sum(value * value for value in vector))
        if norm:
            vector = [value / norm for value in vector]
        return vector


@lru_cache(maxsize=1)
def get_embeddings():
    return LocalTextEmbeddings()
