"""Generate inert, synthetic phishing-shaped URLs for local detector testing."""

import argparse
import csv
import random
from pathlib import Path


BRANDS = [
    "paypal",
    "sbi-online",
    "hdfcbank",
    "icicibank",
    "amazon-in",
    "google-security",
    "microsoft365",
    "netflix-billing",
    "apple-id",
    "upi-verify",
    "irctc-booking",
    "epfo-india",
    "income-tax-efiling",
]

ACTIONS = [
    "login",
    "verify-account",
    "update-kyc",
    "secure-auth",
    "confirm-payment",
    "suspended-alert",
    "unlock-wallet",
    "reset-password",
    "claim-refund",
]

PATHS = [
    "auth/session/validate",
    "account/billing/update",
    "security/check/token",
    "webscr/cmd=_login-run",
    "kyc/pan-aadhaar/verify",
    "portal/user/signin",
]

PATTERNS = ("subdomain", "ip", "at_symbol", "hyphen_long", "redirect")
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "suspicious_urls_1000.csv"


def generate_urls(count: int, seed: int) -> list[str]:
    """Create unique URLs using reserved .test domains and TEST-NET-2 IPs."""
    rng = random.Random(seed)
    urls = []

    for index in range(count):
        pattern = PATTERNS[index % len(PATTERNS)]
        brand = rng.choice(BRANDS)
        action = rng.choice(ACTIONS)
        path = rng.choice(PATHS)
        token = 100_000 + index

        if pattern == "subdomain":
            url = (
                f"http://{brand}.{action}.secure-portal-{token}.test/"
                f"{path}?id={token}"
            )
        elif pattern == "ip":
            ip = f"198.51.100.{1 + index % 254}"
            url = f"http://{ip}/{brand}/{action}/{path}?session={token}"
        elif pattern == "at_symbol":
            url = (
                f"https://www.{brand}.com@{action}-verify-{token}.test/"
                f"{path}"
            )
        elif pattern == "hyphen_long":
            url = (
                f"http://www-{brand}-{action}-support-center-{token}.test/"
                f"{path}/redirect?ref={token}&auth=true"
            )
        else:
            url = (
                f"http://short-redirect-{token}.test/"
                f"goto/{brand}-{action}-{token}?action=verify-account"
            )

        urls.append(url)

    return urls


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be a positive integer")

    urls = generate_urls(args.count, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["url", "label"])
        writer.writerows((url, "suspicious") for url in urls)

    print(f"Saved {len(urls)} unique synthetic URLs to {args.output}")
    print("All hosts use the reserved .test domain or TEST-NET-2 IP range.")


if __name__ == "__main__":
    main()
