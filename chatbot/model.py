"""Intent classification model built with TF-IDF + Logistic Regression.

The classifier follows the method described in the accompanying journal paper
("Pengembangan Chatbot Analisis Data Mahasiswa dengan TF-IDF dan Logistic
Regression"), extended with cross-validated hyperparameter selection so the
evaluation numbers reported here are honest estimates of real-world accuracy
rather than overfit train-set scores.

Pipeline
--------
TfidfVectorizer(ngram_range, min_df, sublinear_tf) -> LogisticRegression(C, class_weight)

All artifacts are small and trained from data/intents.json, so the model can be
rebuilt at any time with:  python scripts/train_model.py
"""

import json
import pickle
import warnings
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline

warnings.filterwarnings("ignore", category=UserWarning, module="sklearn.utils._response")
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn.base")

BASE_DIR = Path(__file__).resolve().parent.parent
INTENTS_PATH = BASE_DIR / "data" / "intents.json"
MODEL_PATH = BASE_DIR / "models" / "intent_classifier.pkl"

RANDOM_STATE = 42


def load_intents(path: Path = INTENTS_PATH) -> dict:
    """Load the intents definition (tags, patterns, responses) from JSON."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_training_set(path: Path = INTENTS_PATH):
    """Flatten intents.json into (texts, labels) pairs for supervised learning."""
    intents = load_intents(path)
    texts = []
    labels = []
    for intent in intents["intents"]:
        for pattern in intent["patterns"]:
            texts.append(pattern.strip().lower())
            labels.append(intent["tag"])
    return texts, labels


def build_pipeline(ngram_range=(1, 2), min_df=1, sublinear_tf=True, C=1.0, class_weight="balanced", max_iter=2000):
    """Create the TF-IDF + Logistic Regression pipeline."""
    return make_pipeline(
        TfidfVectorizer(
            ngram_range=ngram_range,
            min_df=min_df,
            sublinear_tf=sublinear_tf,
            token_pattern=r"(?u)\b\w+\b",
        ),
        LogisticRegression(C=C, class_weight=class_weight, max_iter=max_iter),
    )


SEARCH_SPACE = [
    {
        "tfidfvectorizer__ngram_range": [(1, 1), (1, 2)],
        "tfidfvectorizer__sublinear_tf": [True],
        "logisticregression__C": [0.5, 1.0, 5.0, 10.0],
    },
]


def select_best_params(verbose: bool = False) -> dict:
    """Pick hyperparameters via stratified 5-fold cross-validation.

    Keeps the search space deliberately small so the winning configuration is
    chosen by generalization (CV score), not by memorizing the training split.
    """
    texts, labels = build_training_set()
    grid = GridSearchCV(
        build_pipeline(),
        SEARCH_SPACE,
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE),
        scoring="accuracy",
        n_jobs=-1,
        refit=True,
        return_train_score=True,
    )
    grid.fit(texts, labels)

    if verbose:
        print("\nHyperparameter search (stratified 5-fold CV):")
        for mean, std, train, params in sorted(
            zip(
                grid.cv_results_["mean_test_score"],
                grid.cv_results_["std_test_score"],
                grid.cv_results_["mean_train_score"],
                grid.cv_results_["params"],
            ),
            key=lambda x: -x[0],
        ):
            print(f"  CV={mean:.4f} ± {std:.4f} | train={train:.4f} | {params}")

    return grid.best_params_


def evaluate_pipeline(pipeline, x_test, y_test) -> dict:
    """Return a dict of evaluation metrics for the held-out test set."""
    y_pred = pipeline.predict(x_test)
    report = classification_report(y_test, y_pred, zero_division=0)
    return {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "report": report,
    }


PREFIXES = ("tfidfvectorizer__", "logisticregression__")


def strip_param_prefix(params: dict) -> dict:
    """Turn GridSearchCV's prefixed param names back into build_pipeline kwargs."""
    cleaned = {}
    for key, value in params.items():
        for prefix in PREFIXES:
            if key.startswith(prefix):
                key = key[len(prefix):]
                break
        cleaned[key] = value
    return cleaned


def train_and_save_model(path: Path = MODEL_PATH, verbose: bool = True) -> dict:
    """Train the final model on an 80/20 stratified split and persist it.

    The model is fitted on the full training fold using the best cross-validated
    hyperparameters found by select_best_params().
    """
    texts, labels = build_training_set()

    x_train, x_test, y_train, y_test = train_test_split(
        texts,
        labels,
        test_size=0.2,
        stratify=labels,
        random_state=RANDOM_STATE,
    )

    best = strip_param_prefix(select_best_params(verbose=verbose))
    pipeline = build_pipeline(**best)
    pipeline.fit(x_train, y_train)

    metrics = evaluate_pipeline(pipeline, x_test, y_test)

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(pipeline, f)

    if verbose:
        print(f"\nBest hyperparameters : {best}")
        print(f"Held-out accuracy    : {metrics['accuracy']:.4f}")
        print("\nClassification report (20% held-out test set):")
        print(metrics["report"])
        print(f"Model saved to : {path}")

    return metrics


def load_model(path: Path = MODEL_PATH):
    """Load a persisted model; retrain automatically if missing or corrupt."""
    try:
        with open(path, "rb") as f:
            return pickle.load(f)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError, ModuleNotFoundError):
        train_and_save_model(path, verbose=False)
        with open(path, "rb") as f:
            return pickle.load(f)
