"""Construct unfitted baseline pipelines."""

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from ..features.engineering import (
    build_approval_features,
    build_extended_approval_features,
)
from ..features.preprocessing import build_preprocessor


def build_classifier_pipeline(estimator, *, include_promised_lead=False):
    """Wrap an unfitted classifier with the shared timestamp feature pipeline."""
    engineer = build_extended_approval_features if include_promised_lead else build_approval_features
    return Pipeline([
        ("engineering", FunctionTransformer(engineer)),
        ("preprocessing", build_preprocessor(include_promised_lead=include_promised_lead)),
        ("classifier", estimator),
    ])


def build_baseline(*, constant=False):
    """Build a pipeline accepting source timestamp DataFrames."""
    estimator = (DummyClassifier(strategy="prior") if constant else
                 LogisticRegression(max_iter=1000, random_state=42))
    return build_classifier_pipeline(estimator)
