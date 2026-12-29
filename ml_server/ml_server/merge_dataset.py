"""
merge_dataset.py

Normalize and merge an external CSV of URL records into a simple `dataset.csv`
with columns: `url,label` where label is 0 (safe) or 1 (phishing).

Usage:
    python merge_dataset.py --source "D:\\path\\to\\dataset_phishing.csv" --output dataset.csv

The script will attempt to autodetect URL and label/status columns, map common
string labels ("phishing","legitimate","malicious","benign") to 1/0, coerce
numeric labels, deduplicate by URL (keeping any phishing label if conflicts),
and write the resulting CSV to `output` in the current folder.
"""
import argparse
import os
import sys
import pandas as pd

COMMON_LABEL_MAP = {
    'phishing': 1,
    'phish': 1,
    'malicious': 1,
    'legitimate': 0,
    'legit': 0,
    'benign': 0,
    'safe': 0,
    'safE': 0,
}

URL_KEYWORDS = ['url', 'link', 'address', 'site']
LABEL_KEYWORDS = ['label', 'status', 'class', 'target']


def find_column(cols, keywords):
    low = {c.lower(): c for c in cols}
    for k in keywords:
        for lk, orig in low.items():
            if k in lk:
                return orig
    return None


def normalize_label(val):
    if pd.isna(val):
        return None
    if isinstance(val, (int, float)):
        try:
            return int(val)
        except Exception:
            return None
    s = str(val).strip().lower()
    if s in COMMON_LABEL_MAP:
        return COMMON_LABEL_MAP[s]
    # try numeric in string
    try:
        return int(float(s))
    except Exception:
        return None


def main(source_path: str, output_path: str):
    if not os.path.exists(source_path):
        print(f"[error] Source file not found: {source_path}", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(source_path)
    if df.empty:
        print("[error] Source CSV is empty", file=sys.stderr)
        sys.exit(1)

    url_col = find_column(df.columns, URL_KEYWORDS)
    label_col = find_column(df.columns, LABEL_KEYWORDS)

    if url_col is None:
        # try common fallback: first column
        url_col = df.columns[0]
        print(f"[warning] Couldn't auto-detect URL column; using first column '{url_col}'")

    if label_col is None:
        # try last column
        label_col = df.columns[-1]
        print(f"[warning] Couldn't auto-detect label column; using last column '{label_col}'")

    out = df[[url_col, label_col]].copy()
    out.columns = ['url', 'label_raw']

    # normalize urls
    out['url'] = out['url'].astype(str).str.strip()

    # normalize labels
    out['label'] = out['label_raw'].apply(normalize_label)

    # Map any remaining textual labels
    mask_text = out['label'].isnull() & out['label_raw'].notnull()
    if mask_text.any():
        out.loc[mask_text, 'label'] = out.loc[mask_text, 'label_raw'].astype(str).str.strip().str.lower().map(COMMON_LABEL_MAP)

    # Drop rows without url or label
    before = len(out)
    out = out.dropna(subset=['url'])
    out = out[out['url'] != '']
    out = out.dropna(subset=['label'])
    after = len(out)

    if after == 0:
        print('[error] No usable rows after normalization (no URL/label pairs)', file=sys.stderr)
        sys.exit(1)

    # Ensure labels are integers
    out['label'] = out['label'].astype(int)

    # If duplicates exist, prefer phishing (1) if any conflict: take max
    out = out.groupby('url', as_index=False)['label'].max()

    # Save to CSV
    out[['url', 'label']].to_csv(output_path, index=False)

    print(f"Wrote {len(out)} unique records to {output_path} (source rows: {before}, kept: {after})")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Normalize external dataset CSV to url,label format')
    parser.add_argument('--source', required=True, help='Path to source CSV (absolute or relative)')
    parser.add_argument('--output', default='dataset.csv', help='Output CSV path')
    args = parser.parse_args()

    main(args.source, args.output)
