
import re


def clean_text(text):
    if text is None:
        return ""

    text = str(text).lower()

    text = re.sub(r"http\S+|www\S+", " ", text)

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_features(job):
    description = clean_text(job.get("description", ""))

    payment_words = [
        "registration fee",
        "security deposit",
        "processing fee",
        "training fee",
        "pay upfront",
        "refundable fee",
    ]

    guarantee_words = [
        "guaranteed job",
        "guaranteed placement",
        "no interview",
        "100 percent placement",
    ]

    urgent_words = [
        "urgent hiring",
        "immediately",
        "limited slots",
        "apply now",
    ]

    payment_flag = int(
        any(word in description for word in payment_words)
    )

    guarantee_flag = int(
        any(word in description for word in guarantee_words)
    )

    urgent_flag = int(
        any(word in description for word in urgent_words)
    )

    return {
        "payment_flag": payment_flag,
        "guarantee_flag": guarantee_flag,
        "urgent_flag": urgent_flag,
    }
