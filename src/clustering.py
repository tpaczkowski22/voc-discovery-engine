"""Cluster Google Play reviews. Assigned to Wiktor."""

from pathlib import Path
from typing import Optional, Tuple, Union

import pandas as pd


def load_reviews(
    path: Optional[Union[str, Path]] = None,
) -> pd.DataFrame:
    """Load cleaned reviews from a Parquet file.

    By default, reads ``data/reviews_raw.parquet`` from the project root.
    """
    input_path = (
        Path(path)
        if path is not None
        else Path(__file__).resolve().parents[1] / "data" / "reviews_raw.parquet"
    )
    if not input_path.is_file():
        raise FileNotFoundError(f"Reviews Parquet file not found: {input_path}")

    return pd.read_parquet(input_path)


def split_reviews_by_score(
    reviews: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Separate positive reviews from reviews that need clustering."""
    if "score" not in reviews.columns:
        raise ValueError("Reviews data must contain a 'score' column.")

    try:
        scores = pd.to_numeric(reviews["score"], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValueError("Review scores must be integers from 1 to 5.") from error

    if scores.isna().any() or not scores.isin([1, 2, 3, 4, 5]).all():
        raise ValueError("Review scores must be integers from 1 to 5.")

    positive_mask = scores.isin([4, 5])
    positive_reviews = reviews.loc[positive_mask].copy()
    positive_reviews["cluster_id"] = -1

    reviews_to_cluster = reviews.loc[scores.isin([1, 2, 3])].copy()
    return positive_reviews, reviews_to_cluster
