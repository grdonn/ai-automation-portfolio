"""
Web Scraper + AI Classifier — portfolyo gösterimi.

Bir URL listesinden HTML çeker, ana içeriği çıkarır, kategorize eder
(AI News / Product Launch / Tutorial / Opinion / Other), bir cümlelik
özet üretir ve sonuçları CSV'ye yazar.

DEMO MOD: URL'ler yerine 5 önceden kaydedilmiş HTML parçası kullanır
(şebekesiz çalışır, dış bağımlılık yok). Üretimde:
    - requests + BeautifulSoup + trafilatura canlı scraping
    - Claude API ile kategorize + özet
    - Günlük cron, Google Sheets çıktı, Slack bildirim

Çalıştırma:
    python scrape_and_classify.py
"""
import csv
import re
from pathlib import Path

# --- DEMO input (üretimde requests.get + trafilatura.extract ile değiştir) ---
SAMPLE_ARTICLES = [
    {
        "url": "https://example.com/a1",
        "title": "OpenAI releases GPT-5 with 10x longer context",
        "body": "OpenAI announced GPT-5 today, featuring a 10-million token context window and improved reasoning. The new model will be rolled out to enterprise customers first.",
    },
    {
        "url": "https://example.com/a2",
        "title": "Introducing Acme Analytics 3.0",
        "body": "We're excited to launch Acme Analytics 3.0, now with real-time dashboards, Slack alerts, and a new pricing tier at $49/month. Try it free for 14 days.",
    },
    {
        "url": "https://example.com/a3",
        "title": "How to build a RAG pipeline in 30 minutes",
        "body": "In this step-by-step tutorial, we'll walk through building a retrieval-augmented generation pipeline using Claude, Pinecone, and LlamaIndex. You'll need basic Python knowledge.",
    },
    {
        "url": "https://example.com/a4",
        "title": "Why most AI startups will fail in 2026",
        "body": "I've seen dozens of AI companies raise millions only to burn out in a year. Here's my take on what separates the winners from the also-rans.",
    },
    {
        "url": "https://example.com/a5",
        "title": "Anthropic launches Claude 5 with agentic capabilities",
        "body": "Anthropic unveiled Claude 5 today, with native tool use, long-running agent support, and improved coding benchmarks. Available in the API immediately.",
    },
]


CATEGORIES = {
    "AI News":        ["releases", "announced", "unveiled", "launches", "new model", "gpt", "claude", "anthropic", "openai"],
    "Product Launch": ["introducing", "we're excited to launch", "try it free", "new pricing", "3.0", "2.0"],
    "Tutorial":       ["how to", "step-by-step", "walk through", "guide", "you'll need"],
    "Opinion":        ["i've seen", "my take", "why most", "why all", "here's what"],
}


def classify(title: str, body: str) -> str:
    text = f"{title} {body}".lower()
    scores = {cat: sum(1 for kw in kws if kw in text) for cat, kws in CATEGORIES.items()}
    best_cat = max(scores, key=scores.get)
    return best_cat if scores[best_cat] > 0 else "Other"


def summarize(title: str, body: str, max_words: int = 20) -> str:
    """Üretimde: Claude ile yarat. Demo: ilk cümleyi kısalt."""
    first = re.split(r"(?<=[.!?])\s+", body.strip())[0]
    words = first.split()
    if len(words) > max_words:
        return " ".join(words[:max_words]) + "..."
    return first


def score_relevance(title: str, body: str) -> int:
    """Return 1-5 relevance score for an 'AI automation' newsletter.
    Üretimde: Claude, okuyucu profiline göre. Demo: anahtar kelime sayımı."""
    keywords = ["ai", "gpt", "claude", "automation", "agent", "llm", "rag", "pipeline"]
    text = f"{title} {body}".lower()
    hits = sum(1 for k in keywords if k in text)
    return min(5, max(1, hits))


def process(articles: list[dict]) -> list[dict]:
    out = []
    for a in articles:
        category = classify(a["title"], a["body"])
        summary = summarize(a["title"], a["body"])
        relevance = score_relevance(a["title"], a["body"])
        out.append({
            "url": a["url"],
            "title": a["title"],
            "category": category,
            "relevance": relevance,
            "summary": summary,
        })
    return out


def write_csv(rows: list[dict], path: Path):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["url", "title", "category", "relevance", "summary"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    results = process(SAMPLE_ARTICLES)
    out_path = Path(__file__).parent / "output.csv"
    write_csv(results, out_path)

    print(f"Processed {len(results)} articles:\n")
    print(f"{'Rel':<4} {'Category':<16} Title")
    print("-" * 70)
    for r in sorted(results, key=lambda x: -x["relevance"]):
        print(f"{r['relevance']:<4} {r['category']:<16} {r['title'][:50]}")
    print(f"\n✓ CSV written to {out_path}")
