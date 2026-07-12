from __future__ import annotations

import re
from typing import Dict, List, Optional

import numpy as np
import scipy.sparse as sp
from sklearn.base import BaseEstimator, TransformerMixin


class KeywordFeatures(BaseEstimator, TransformerMixin):
    """
    Lexicon -> numeric features (one column per label).
    - mode: "binary" or "count"
    - lowercase: if True, we lowercase text AND keywords (no IGNORECASE needed)
    - labels: optional explicit label order for stable columns (recommended: CATEGORIES)
    """

    def __init__(
        self,
        lexicon: Dict[str, List[str]],
        mode: str = "binary",
        lowercase: bool = True,
        labels: Optional[List[str]] = None,
    ):
        self.lexicon = lexicon or {}
        if mode not in ("binary", "count"):
            raise ValueError("mode must be 'binary' or 'count'")
        self.mode = mode
        self.lowercase = lowercase
        self.labels = labels  # if provided, enforce stable order

    @staticmethod
    def _is_simple_english_word(s: str) -> bool:
        # boundary-safe: only letters/numbers/underscore (no spaces, no punctuation, no Burmese)
        return bool(re.fullmatch(r"[A-Za-z0-9_]+", s))

    def fit(self, X, y=None):
        # stable label order
        if self.labels:
            self._labels = [lab for lab in self.labels if lab in self.lexicon]
        else:
            self._labels = list(self.lexicon.keys())

        self._patterns = {}

        for label in self._labels:
            pats = []
            for kw in self.lexicon.get(label, []):
                if not kw:
                    continue

                k = kw.strip()
                if self.lowercase:
                    k = k.lower()

                esc = re.escape(k)

                # Use \b boundaries only for simple English words
                if self._is_simple_english_word(k):
                    pat = re.compile(rf"\b{esc}\b")
                else:
                    # phrases / Burmese / punctuation: safer as plain substring regex
                    pat = re.compile(esc)

                pats.append(pat)

            self._patterns[label] = pats

        return self

    def transform(self, X):
        X = np.asarray(list(X), dtype=object)
        out = np.zeros((len(X), len(self._labels)), dtype=np.float32)

        for i, text in enumerate(X):
            s = "" if text is None else str(text)
            if self.lowercase:
                s = s.lower()

            for j, label in enumerate(self._labels):
                pats = self._patterns.get(label, [])
                if not pats:
                    continue

                if self.mode == "binary":
                    out[i, j] = 1.0 if any(p.search(s) for p in pats) else 0.0
                else:
                    out[i, j] = float(sum(len(p.findall(s)) for p in pats))

        # If using raw counts, apply a safe log(1+count) transform to avoid domination
        # of these features vs. TF-IDF. This preserves monotonicity while damping large
        # counts from noisy repetitions.
        if self.mode == "count":
            out = np.log1p(out)

        # return sparse to combine nicely with TF-IDF
        return sp.csr_matrix(out)

    def get_feature_names_out(self, input_features=None):
        return np.array([f"kw__{lab}" for lab in self._labels], dtype=object)
