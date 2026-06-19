import re


LABEL_DISPLAY_NAMES = {
    "billing inquiry": "Billing Inquiry",
    "cancellation request": "Cancellation Request",
    "product inquiry": "Product Inquiry",
    "refund request": "Refund Request",
    "technical issue": "Technical Issue",
}


def normalize_text(text: str) -> str:
    """Clean ticket text so training and prediction use the same format."""
    text = str(text).lower()
    text = re.sub(r"\{[^}]+\}", " ", text)
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_label(label: str) -> str:
    """Convert dataset labels to consistent title case."""
    cleaned = str(label).strip().lower()
    return LABEL_DISPLAY_NAMES.get(cleaned, str(label).strip().title())


def override_ticket_type(subject: str, description: str, fallback_label: str) -> str:
    """Use simple keyword rules for clearer user-facing categories when possible."""
    text = normalize_text(f"{subject} {description}")

    patterns = [
        (
            "Account Access",
            [
                r"\blogin\b",
                r"\bsign in\b",
                r"\bpassword\b",
                r"\baccount\b",
                r"\baccess\b",
                r"\binvalid credentials\b",
                r"\bforgot my password\b",
            ],
        ),
        (
            "Network Problem",
            [
                r"\bnetwork\b",
                r"\binternet\b",
                r"\bwifi\b",
                r"\bconnect(ion|ivity)?\b",
                r"\boffline\b",
                r"\bnot connecting\b",
                r"\bsignal\b",
            ],
        ),
        (
            "Data Loss",
            [
                r"\blost data\b",
                r"\bdata loss\b",
                r"\bdeleted\b",
                r"\brecover\b",
                r"\bmissing files?\b",
                r"\bbackup\b",
            ],
        ),
        (
            "Billing Inquiry",
            [
                r"\bbilling\b",
                r"\binvoice\b",
                r"\bcharged?\b",
                r"\bpayment\b",
                r"\bcard\b",
                r"\brefund\b",
            ],
        ),
        (
            "Cancellation Request",
            [
                r"\bcancel\b",
                r"\bcancellation\b",
                r"\bterminate\b",
                r"\bclose my account\b",
                r"\bstop subscription\b",
            ],
        ),
        (
            "Product Inquiry",
            [
                r"\bproduct\b",
                r"\bcompatibility\b",
                r"\brecommendation\b",
                r"\bspecification\b",
                r"\bfeatures?\b",
                r"\bsetup\b",
                r"\binstallation\b",
            ],
        ),
    ]

    for label, rule_patterns in patterns:
        if any(re.search(rule, text) for rule in rule_patterns):
            return label

    return normalize_label(fallback_label)
