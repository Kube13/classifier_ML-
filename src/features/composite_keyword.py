from __future__ import annotations

from typing import Dict, Iterable, List, Optional

import numpy as np
import scipy.sparse as sp
from sklearn.base import BaseEstimator, TransformerMixin

from src.features.keyword_features import KeywordFeatures


class CompositeKeywordTransformer(BaseEstimator, TransformerMixin):
    """Composite transformer that runs KeywordFeatures then applies per-label scaling.

    Parameters
    - lexicon: dict[label -> list[keywords]]
    - mode: 'binary'|'count'
    - labels: list[str] order of columns (required to stabilize output columns)
    - label_weights: dict[label->float] or iterable of floats; unspecified labels default to 1.0
    - lowercase: whether to lowercase texts and keywords
    """

    def __init__(
        self,
        lexicon: Dict[str, List[str]],
        mode: str = "binary",
        labels: Optional[List[str]] = None,
        label_weights: Optional[Dict[str, float] | Iterable[float]] = None,
        lowercase: bool = True,
    ):
        self.lexicon = lexicon or {}
        self.mode = mode
        self.labels = labels
        self.label_weights = label_weights or {}
        self.lowercase = lowercase

    def fit(self, X=None, y=None):
        # Determine labels order
        if self.labels:
            self._labels = [lab for lab in self.labels if lab in self.lexicon]
        else:
            self._labels = list(self.lexicon.keys())

        # Create and fit internal KeywordFeatures with stable labels
        self._kw = KeywordFeatures(lexicon=self.lexicon, mode=self.mode, lowercase=self.lowercase, labels=self._labels)
        # KeywordFeatures has no state dependent on X, but call fit for consistency
        self._kw.fit(X, y)

        # Build weight vector
        if isinstance(self.label_weights, dict):
            self._weight_vec = np.array([float(self.label_weights.get(l, 1.0)) for l in self._labels], dtype=float)
        else:
            # iterable or empty
            lw = np.asarray(list(self.label_weights), dtype=float)
            if lw.size == 0:
                self._weight_vec = np.ones(len(self._labels), dtype=float)
            else:
                if lw.size != len(self._labels):
                    raise ValueError("length of label_weights does not match number of labels")
                self._weight_vec = lw

        return self

    def transform(self, X):
        # Use internal KeywordFeatures to produce sparse matrix
        X_kw = self._kw.transform(X)

        if not sp.issparse(X_kw):
            X_kw = sp.csr_matrix(X_kw)

        # Apply per-column scaling
        D = sp.diags(self._weight_vec, format="csr")
        return X_kw.dot(D)

    def get_feature_names_out(self, input_features=None):
        return np.array([f"kw__{lab}" for lab in self._labels], dtype=object)
