"""
Email Triage Agent — portfolyo gösterimi.

Bir JSONL gelen kutusu dosyası okur. Her e-posta için:
  1. Kategoriye ayırır (Urgent / Lead / Support / Billing / Newsletter / Spam)
  2. Aciliyet puanı verir (1-5)
  3. Tek cümlelik özet üretir
  4. Rutinler için taslak cevap yazar

DEMO MOD: LLM çağrısı YOK — deterministik kural tabanlı ajan, ücretsiz çalışır,
pipeline'ı gösterir. Üretimde her "classify()" ve "draft_reply()" çağrısı
Claude API ile değiştirilir (aşağıdaki yorum satırlarına bakın).

Çalıştırma:
    python triage.py inbox.jsonl triaged.jsonl drafts/
"""
import json
import sys
import re
from pathlib import Path
from datetime import datetime


URGENT_WORDS = {"urgent", "asap", "critical", "down", "outage", "emergency", "broken", "refund now"}
LEAD_WORDS = {"quote", "pricing", "demo", "interested", "trial", "enterprise", "proposal"}
SUPPORT_WORDS = {"help", "issue", "bug", "problem", "error", "not working", "question"}
BILLING_WORDS = {"invoice", "payment", "billing", "charge", "subscription", "receipt"}
NEWSLETTER_WORDS = {"unsubscribe", "newsletter", "weekly digest", "promo", "deal", "sale"}


def classify(subject: str, body: str) -> tuple[str, int]:
    """Return (category, urgency 1-5).

    Üretimde değiştir:
        prompt = f"Classify this email into one of: Urgent, Lead, Support, Billing, Newsletter, Spam. Return JSON. Subject: {subject}. Body: {body[:500]}"
        response = claude.messages.create(model="claude-haiku-4-5", ...)
    """
    text = f"{subject} {body}".lower()
    words = set(re.findall(r"\w+", text))

    if words & URGENT_WORDS:
        return "Urgent", 5
    if words & LEAD_WORDS:
        return "Lead", 4
    if words & BILLING_WORDS:
        return "Billing", 3
    if words & SUPPORT_WORDS:
        return "Support", 3
    if words & NEWSLETTER_WORDS:
        return "Newsletter", 1
    return "Other", 2


def summarize(subject: str, body: str) -> str:
    """First meaningful sentence as summary. Üretimde Claude ile 15 kelime özet."""
    clean = re.sub(r"\s+", " ", body.strip())
    first_sentence = re.split(r"(?<=[.!?])\s+", clean)[0]
    return first_sentence[:150]


DRAFT_TEMPLATES = {
    "Lead": (
        "Hi {name},\n\nThanks for reaching out — happy to walk you through "
        "pricing and set up a quick demo. Would a 15-minute call this week work?\n\n"
        "Best,\n{me}"
    ),
    "Billing": (
        "Hi {name},\n\nThanks for flagging this. Let me check your account and "
        "circle back within one business day with a clear answer.\n\nBest,\n{me}"
    ),
    "Support": (
        "Hi {name},\n\nSorry for the trouble. Could you share a screenshot or "
        "the exact steps you took when you saw this? I'll investigate right away.\n\nBest,\n{me}"
    ),
    "Urgent": None,
    "Newsletter": None,
    "Other": None,
    "Spam": None,
}


def extract_name(from_field: str) -> str:
    m = re.match(r"([^<@]+?)(?:\s*<|@)", from_field)
    return m.group(1).strip() if m else "there"


def draft_reply(category: str, from_field: str, me: str = "Taha") -> str | None:
    tpl = DRAFT_TEMPLATES.get(category)
    if not tpl:
        return None
    return tpl.format(name=extract_name(from_field), me=me)


def triage_file(inbox_path: Path, out_path: Path, drafts_dir: Path):
    drafts_dir.mkdir(exist_ok=True, parents=True)
    rows = []
    drafted = 0
    with inbox_path.open() as f:
        for line in f:
            email = json.loads(line)
            category, urgency = classify(email["subject"], email["body"])
            summary = summarize(email["subject"], email["body"])
            reply = draft_reply(category, email["from"])

            result = {
                "id": email["id"],
                "from": email["from"],
                "subject": email["subject"],
                "category": category,
                "urgency": urgency,
                "summary": summary,
                "has_draft": reply is not None,
            }
            rows.append(result)

            if reply:
                (drafts_dir / f"draft_{email['id']}.txt").write_text(reply)
                drafted += 1

    with out_path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    # Summary
    by_cat = {}
    for r in rows:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
    print(f"Processed {len(rows)} emails:")
    for cat, count in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {cat:12s} {count}")
    print(f"\n{drafted} draft replies written to {drafts_dir}")
    print(f"Structured output → {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python triage.py <inbox.jsonl> <out.jsonl> <drafts_dir>")
        sys.exit(1)
    triage_file(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
