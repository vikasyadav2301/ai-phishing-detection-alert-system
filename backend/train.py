import argparse
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split

from features import FEATURE_NAMES, extract_features, features_to_vector

MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"

DEMO_LEGIT_URLS = [
    "https://www.google.com/",
    "https://github.com/explore",
    "https://docs.python.org/3/",
    "https://www.wikipedia.org/",
    "https://developer.chrome.com/docs/extensions/",
    "https://fastapi.tiangolo.com/tutorial/",
    "https://www.microsoft.com/en-in/",
    "https://www.apple.com/in/",
    "https://stackoverflow.com/questions",
    "https://www.amazon.in/",
    "https://www.linkedin.com/feed/",
    "https://scikit-learn.org/stable/",
    "https://pandas.pydata.org/docs/",
    "https://www.mozilla.org/en-US/firefox/",
    "https://www.bbc.com/news",
    "https://news.ycombinator.com/",
    "https://www.npmjs.com/",
    "https://www.coursera.org/",
]

DEMO_PHISHING_URLS = [
    "http://secure-login-verify-bank.example/update?account=1&confirm=true",
    "http://192.0.2.15/login/verify-account.php?reset=1",
    "http://paypal-billing-urgent-support.example/signin//confirm?id=99213",
    "http://account.update.secure.verify-user.example/reset?user=10293&token=88",
    "http://xn--pple-43d.example/login/security-check",
    "http://free-bonus-wallet-claim.example/confirm?wallet=123456&urgent=yes",
    "http://bank-alert@verify-account-now.example/signin",
    "http://198.51.100.42/secure/billing-update/index.html?step=2&ref=9041",
    "http://bit.ly/3x9K2login?verify=1",
    "http://microsoft-support-reset-password.example/account/login?id=441122",
    "http://verify.your.bank.account.login-portal.example/update?session=7788",
    "http://amazon-order-confirm-urgent.example/billing//verify?order=554321",
    "http://203.0.113.9/wallet/confirm-recovery?key=112233",
    "http://google-account-security-alert.example/signin/update?attempt=3&fix=1",
    "http://tinyurl.com/secure-bank-reset",
    "http://user@secure-update-billing-service.example/confirm?card=12",
    "http://xn--microsft-94a.example/login/verify?portal=true",
    "http://insta-free-bonus-login-check.example/account/confirm?u=88119&p=1",
]


def load_dataset(csv_path: str | None) -> tuple[pd.DataFrame, str]:
    if csv_path:
        df = pd.read_csv(csv_path)
        if not {"url", "label"}.issubset(df.columns):
            raise ValueError("CSV must contain 'url' and 'label' columns (0=legitimate, 1=phishing).")
        df = df[["url", "label"]].dropna().drop_duplicates(subset=["url"])
        df["label"] = df["label"].astype(int)
        return df, f"custom_csv:{Path(csv_path).name}"

    print(
        "WARNING: No --csv supplied. Training on 36 synthetic smoke-test URLs only.\n"
        "Pass --csv path/to/labeled_urls.csv with real datasets before reporting metrics."
    )
    rows = [{"url": u, "label": 0} for u in DEMO_LEGIT_URLS] + [
        {"url": u, "label": 1} for u in DEMO_PHISHING_URLS
    ]
    return pd.DataFrame(rows), "synthetic_smoke_test"


def train(csv_path: str | None) -> None:
    df, dataset_mode = load_dataset(csv_path)
    X = pd.DataFrame(
        [features_to_vector(extract_features(str(url))) for url in df["url"]],
        columns=FEATURE_NAMES,
    )
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print(f"\nDataset mode: {dataset_mode} | Rows: {len(df)}")
    print("\nClassification Report (Holdout Set):")
    print(classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))
    print(f"ROC-AUC: {roc_auc_score(y_test, y_prob):.4f}")

    bundle = {
        "model": model,
        "feature_names": FEATURE_NAMES,
        "dataset_mode": dataset_mode,
    }
    joblib.dump(bundle, MODEL_PATH)
    print(f"\nSaved model bundle to {MODEL_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Random Forest URL phishing detector.")
    parser.add_argument("--csv", type=str, default=None, help="Path to CSV with url,label columns")
    args = parser.parse_args()
    train(args.csv)