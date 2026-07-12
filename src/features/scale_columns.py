from __future__ import annotations

from typing import Dict, Iterable, List, Optional

import numpy as np
import scipy.sparse as sp
from sklearn.base import BaseEstimator, TransformerMixin


class ScaleColumns(BaseEstimator, TransformerMixin):
    """Scale each column of a sparse matrix by a scalar weight.

    Parameters
    - weights: dict[label->float] or iterable of floats
    - labels: optional list[str] specifying column order (required if weights is a dict)
    """

    def __init__(self, weights: Optional[Dict[str, float] | Iterable[float]] = None, labels: Optional[List[str]] = None):
        self.weights = weights or {}
        self.labels = labels

    def fit(self, X, y=None):
        # X is expected to be sparse matrix; determine number of columns
        n_cols = X.shape[1]

        if isinstance(self.weights, dict):
            if not self.labels:
                raise ValueError("labels must be provided when weights is a dict")
            # preserve order of labels to build weight vector
            self._weight_vec = np.array([float(self.weights.get(l, 1.0)) for l in self.labels], dtype=float)
        else:
            # assume iterable of floats
            w = np.asarray(list(self.weights), dtype=float)
            if w.size != n_cols:
                raise ValueError(f"weights length {w.size} doesn't match number of columns {n_cols}")
            self._weight_vec = w

        return self

    def transform(self, X):
        if not sp.issparse(X):
            X = sp.csr_matrix(X)

        # If fit wasn't called with explicit vector, build default
        if not hasattr(self, "_weight_vec"):
            # default weights = 1.0
            self._weight_vec = np.ones(X.shape[1], dtype=float)

        # build diagonal matrix on the right and multiply: (n_samples x n_cols) dot (n_cols x n_cols)
        D = sp.diags(self._weight_vec, format="csr")
        return X.dot(D)

    def get_feature_names_out(self, input_features=None):
        if self.labels is None:
            return None
        return np.array([f"kw__{lab}" for lab in self.labels], dtype=object)
