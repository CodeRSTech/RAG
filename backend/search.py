"""Explicit, local lexical retrieval; no model decides whether to search."""

from sklearn.feature_extraction.text import TfidfVectorizer

from .catalog import Catalog, Product


class ProductSearch:
    """Build and query an in-memory TF-IDF index over a catalog's product text."""

    def __init__(self, catalog: Catalog):
        """Index names, descriptions, and categories or reject unsearchable text."""
        self.catalog = catalog
        self.vectorizer = TfidfVectorizer(stop_words="english")
        texts = [f"{p.name} {p.description} {p.category or ''}" for p in catalog.products]
        try:
            self.index = self.vectorizer.fit_transform(texts)
        except ValueError as exc:
            raise ValueError("Catalog has no searchable terms") from exc

    def retrieve(self, question: str, limit: int = 3) -> list[Product]:
        """Return up to limit positive word-overlap matches in similarity order.

        Ties retain catalog order. Words outside the fitted vocabulary do not
        contribute; an all-unmatched question returns an empty list.
        """
        # TF-IDF vectors are normalized, so their dot product gives cosine similarity.
        query = self.vectorizer.transform([question])
        scores = (self.index @ query.T).toarray().ravel()
        ranked = sorted(range(len(scores)), key=lambda index: (-scores[index], index))
        return [self.catalog.products[i] for i in ranked if scores[i] > 0][:limit]
