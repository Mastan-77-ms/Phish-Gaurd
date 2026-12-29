"""
train_phishing_model.py

Train a Random Forest classifier for phishing URL detection.

Usage:
    python train_phishing_model.py --data dataset.csv --model phishing_model.pkl

Dependencies:
    pandas, scikit-learn, joblib, tldextract
    Install with: pip install -r requirements.txt

The script expects a CSV with columns: `url` and `label` (0 for Safe, 1 for Phishing).
"""

import argparse
import os
import sys
import re
import ipaddress
from typing import Dict

import pandas as pd
import tldextract
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
import joblib


# Risky TLDs to flag as suspicious (extend as needed)
RISKY_TLDS = {".xyz", ".tk", ".top", ".biz", ".info", ".club", ".gq", ".work", ".cn", ".cc", ".online"}
# Words commonly used in phishing URLs
SUSPICIOUS_WORDS = {"login", "verify", "update", "secure", "signin", "account", "bank", "ebay", "paypal", "auth"}


def is_ip_address(host: str) -> int:
    """Return 1 if host is an IP address (IPv4/IPv6), else 0.

    Uses ipaddress module for robust detection.
    """
    if not host or not isinstance(host, str):
        return 0
    try:
        # ipaddress accepts both IPv4 and IPv6
        ipaddress.ip_address(host)
        return 1
    except Exception:
        return 0


def extract_url_features(url: str) -> Dict[str, int]:
    """Extract numeric features from a URL string.

    Returns a dict with the keys required by the training pipeline. If parsing fails,
    conservative default values are returned and a warning is emitted.
    """
    features = {
        "url_length": 0,
        "has_at_symbol": 0,
        "has_ip": 0,
        "has_https": 0,
        "num_subdomains": 0,
        "num_hyphens": 0,
        "suspicious_tld": 0,
        "suspicious_words": 0,
    }

    if not isinstance(url, str) or not url.strip():
        return features

    u = url.strip()
    features["url_length"] = len(u)
    features["has_at_symbol"] = int("@" in u)
    features["has_https"] = int(u.lower().startswith("https://"))

    try:
        # tldextract reliably splits subdomain/domain/suffix independent of scheme
        parsed = tldextract.extract(u)
        subdomain, domain, suffix = parsed.subdomain, parsed.domain, parsed.suffix

        # Build a host candidate (prefer domain+suffix)
        host_candidate = None
        if domain and suffix:
            host_candidate = f"{domain}.{suffix}"
        elif domain:
            host_candidate = domain
        elif parsed.subdomain:
            host_candidate = parsed.subdomain

        # Check for IP in the most likely host part (subdomain may contain IPs)
        # If the URL includes scheme and netloc like http://1.2.3.4/... tldextract still works.
        # Try to extract raw host via regex as backup
        host_for_ip_check = None
        if parsed.subdomain and re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", parsed.subdomain):
            host_for_ip_check = parsed.subdomain
        elif parsed.domain and re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", parsed.domain):
            host_for_ip_check = parsed.domain
        else:
            host_for_ip_check = host_candidate

        features["has_ip"] = is_ip_address(host_for_ip_check) if host_for_ip_check else 0

        # Count subdomains
        features["num_subdomains"] = len([p for p in subdomain.split(".") if p]) if subdomain else 0

        # Hyphens in domain+suffix
        features["num_hyphens"] = host_candidate.count("-") if host_candidate else 0

        # Suspicious TLD check
        tld = f".{suffix}" if suffix else ""
        features["suspicious_tld"] = int(tld.lower() in RISKY_TLDS)

        # Suspicious words anywhere in the url
        low = u.lower()
        features["suspicious_words"] = int(any(w in low for w in SUSPICIOUS_WORDS))

    except Exception as exc:
        print(f"[warning] Failed to parse URL '{u}': {exc}", file=sys.stderr)

    return features


def build_feature_dataframe(url_series: pd.Series) -> pd.DataFrame:
    """Apply feature extraction across a pandas Series of URLs and return feature DataFrame."""
    rows = []
    for i, u in enumerate(url_series.astype(str)):
        try:
            rows.append(extract_url_features(u))
        except Exception as exc:
            # Shouldn't happen because extract_url_features handles errors, but be safe
            print(f"[warning] Exception extracting features for index {i}: {exc}", file=sys.stderr)
            rows.append({
                "url_length": 0,
                "has_at_symbol": 0,
                "has_ip": 0,
                "has_https": 0,
                "num_subdomains": 0,
                "num_hyphens": 0,
                "suspicious_tld": 0,
                "suspicious_words": 0,
            })
    return pd.DataFrame(rows)


def train_and_evaluate(X: pd.DataFrame, y: pd.Series, model_path: str) -> None:
    """Train RandomForest on X,y, print metrics, and save model to model_path."""
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Random Forest classifier
    clf = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42, n_jobs=-1, class_weight='balanced')
    clf.fit(X_train, y_train)

    # Predict and evaluate
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred)

    print("=== Evaluation Metrics ===")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print("Confusion Matrix:")
    print(cm)

    # Persist model
    try:
        joblib.dump(clf, model_path)
        print(f"Model saved to: {model_path}")
    except Exception as exc:
        print(f"[error] Failed to save model to {model_path}: {exc}", file=sys.stderr)


def main(data_path: str, model_path: str) -> None:
    # If the requested path doesn't exist, try common fallback filenames in this folder
    candidates = [data_path, 'dataset.csv', 'phishing_data.csv', 'labeled_urls.csv']
    available = None
    for c in candidates:
        if os.path.exists(c):
            available = c
            break

    if not available:
        raise FileNotFoundError(
            f"Dataset not found. Looked for: {candidates}. Place your CSV in this path or pass --data <path>."
        )

    if available != data_path:
        print(f"[info] Requested dataset '{data_path}' not found; using fallback '{available}'")

    # Load CSV
    df = pd.read_csv(available)
    # Try to normalize column names: find columns that look like url and label
    cols_lower = {c.lower(): c for c in df.columns}
    url_col = None
    label_col = None
    if 'url' in cols_lower:
        url_col = cols_lower['url']
    else:
        # pick first column name containing 'url'
        for k, v in cols_lower.items():
            if 'url' in k:
                url_col = v
                break

    if 'label' in cols_lower:
        label_col = cols_lower['label']
    else:
        # common alternatives: 'class', 'target'
        for alt in ('class', 'target'):
            if alt in cols_lower:
                label_col = cols_lower[alt]
                break

    if url_col is None or label_col is None:
        raise ValueError("Input CSV must contain URL and label columns (e.g., 'url' and 'label'). Found: " + ",".join(df.columns))

    # Rename to standard names for downstream processing
    df = df.rename(columns={url_col: 'url', label_col: 'label'})
    if 'url' not in df.columns or 'label' not in df.columns:
        raise ValueError("Input CSV must contain 'url' and 'label' columns.")

    # Drop rows with missing data in required columns
    df = df.dropna(subset=['url', 'label']).reset_index(drop=True)

    # Build features
    features_df = build_feature_dataframe(df['url'])

    # Ensure same ordering
    X = features_df
    y = df['label'].astype(int)

    # Basic sanity checks
    if X.isnull().any().any():
        raise ValueError('Null values detected in features DataFrame after extraction.')

    train_and_evaluate(X, y, model_path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train RandomForest phishing URL classifier')
    parser.add_argument('--data', default='dataset.csv', help='Path to CSV dataset (url,label)')
    parser.add_argument('--model', default='phishing_model.pkl', help='Output path for trained model')
    args = parser.parse_args()

    try:
        main(args.data, args.model)
    except Exception as e:
        print(f"[error] {e}", file=sys.stderr)
        sys.exit(1)
