"""Recuperación léxica BM25 implementada en Python.

Opcionalmente normaliza cada palabra con el stemmer Snowball en español
(nltk), así "suspender", "suspende" y "suspendido" comparten raíz.
La versión sin stemming se conserva como línea base para comparar.
"""
import math
import re
import unicodedata
from collections import Counter

from nltk.stem.snowball import SnowballStemmer

STOP = set(
    "de la el en y a los las del que se por con para un una al lo como o su sus "
    "es son ser no mas u le si sin ante y e cual cuales cuando hay tiene tengo "
    "puedo puede pueden mi mis mis".split()
)
_STEMMER = SnowballStemmer("spanish")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def tokens(text: str, stem: bool = False):
    out = []
    for t in re.findall(r"[a-z0-9]+", normalize(text)):
        if t in STOP or not (len(t) > 1 or t.isdigit()):
            continue
        out.append(_STEMMER.stem(t) if stem and not t.isdigit() else t)
    return out


class BM25:
    def __init__(self, docs, k1: float = 1.5, b: float = 0.75, stem: bool = False):
        self.k1, self.b, self.stem = k1, b, stem
        self.docs = [tokens(d, stem) for d in docs]
        self.N = len(self.docs)
        self.tf = [Counter(d) for d in self.docs]
        self.dl = [len(d) for d in self.docs]
        self.avgdl = sum(self.dl) / max(self.N, 1)
        self.df = Counter()
        for d in self.docs:
            self.df.update(set(d))

    def idf(self, term: str) -> float:
        n = self.df.get(term, 0)
        return math.log(1 + (self.N - n + 0.5) / (n + 0.5))

    def scores(self, query: str):
        out = [0.0] * self.N
        for term in set(tokens(query, self.stem)):
            idf = self.idf(term)
            for i, tf in enumerate(self.tf):
                f = tf.get(term, 0)
                if f:
                    denom = f + self.k1 * (1 - self.b + self.b * self.dl[i] / self.avgdl)
                    out[i] += idf * f * (self.k1 + 1) / denom
        return out

    def rank(self, query: str, k: int = 10):
        s = self.scores(query)
        order = sorted(range(self.N), key=lambda i: -s[i])
        return [(i, s[i]) for i in order[:k]]
