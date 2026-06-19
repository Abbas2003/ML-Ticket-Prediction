from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

from text_utils import normalize_label, normalize_text


BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "dataset" / "customer_support_tickets.csv"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "model.pkl"
VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"


def load_and_prepare_data(csv_path: Path) -> tuple[pd.Series, pd.Series]:
    """Load CSV and prepare combined text feature + target label."""
    df = pd.read_csv(csv_path)

    # Keep only the columns needed for this classification task.
    subject = df["Ticket Subject"].fillna("").astype(str)
    description = df["Ticket Description"].fillna("").astype(str)
    target = df["Ticket Type"].fillna("Unknown").astype(str).map(normalize_label)

    # Combine subject and description into one text input.
    combined_text = (subject + " " + description).map(normalize_text)

    # Remove rows where text is empty after cleaning.
    valid_mask = combined_text.str.len() > 0
    combined_text = combined_text[valid_mask]
    target = target[valid_mask]

    return combined_text, target


def train() -> None:
    print("Loading and preparing dataset...")
    X, y = load_and_prepare_data(DATASET_PATH)

    # Some classes may have a single sample. Stratify only when possible.
    class_counts = y.value_counts()
    can_stratify = np.all(class_counts.values >= 2)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y if can_stratify else None,
    )

    print("Vectorizing text with TF-IDF...")
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=15000,
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=2,
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    print("Training Logistic Regression model...")
    model = LogisticRegression(max_iter=3000, C=0.8, class_weight="balanced", random_state=42)
    model.fit(X_train_tfidf, y_train)

    print("Evaluating model...")
    y_pred = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {accuracy:.4f}")

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    cm_df = pd.DataFrame(cm, index=labels, columns=labels)
    print("\nConfusion Matrix:")
    print(cm_df)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Vectorizer saved to: {VECTORIZER_PATH}")


if __name__ == "__main__":
    train()
