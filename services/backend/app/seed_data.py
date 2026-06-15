"""
Seed the local knowledge base used by the mock Foundry IQ connector.
File is written to app/data/knowledge.json (sibling 'data' folder).
"""
import json
import os

_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KNOWLEDGE_PATH = os.path.join(_DATA_DIR, "knowledge.json")

_DEFAULT_KNOWLEDGE = [
    {
        "claim_keyword": "water board flooding farmland",
        "truth": False,
        "source": "Waterschap Zuiderzeeland - Crisisplan",
        "url": "https://zuiderzeeland.example/crisisplan",
        "confidence": 0.95,
    },
    {
        "claim_keyword": "unsafe cholera vaccine",
        "truth": False,
        "source": "IFRC Report",
        "url": "https://ifrc.example/report",
        "confidence": 0.95,
    },
    {
        "claim_keyword": "government poisoning water",
        "truth": False,
        "source": "WHO Situation Report",
        "url": "https://who.example/situation",
        "confidence": 0.90,
    },
    {
        "claim_keyword": "official evacuation route",
        "truth": True,
        "source": "Veiligheidsregio Flevoland",
        "url": "https://veiligheidsregioflevoland.example/evacuation",
        "confidence": 0.98,
    },
]


def ensure_knowledge_base() -> None:
    """Write or merge the knowledge base.
    If the file exists, any default entry whose claim_keyword is not yet
    present is appended — existing entries are never overwritten.
    """
    os.makedirs(_DATA_DIR, exist_ok=True)
    if not os.path.exists(KNOWLEDGE_PATH):
        with open(KNOWLEDGE_PATH, "w", encoding="utf-8") as f:
            json.dump(_DEFAULT_KNOWLEDGE, f, indent=2)
        return

    # Merge: add any default entries missing from the current file
    with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
        existing: list[dict] = json.load(f)
    existing_keys = {e.get("claim_keyword", "").lower() for e in existing}
    additions = [
        e for e in _DEFAULT_KNOWLEDGE
        if e.get("claim_keyword", "").lower() not in existing_keys
    ]
    if additions:
        existing.extend(additions)
        with open(KNOWLEDGE_PATH, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2)


if __name__ == "__main__":
    ensure_knowledge_base()
    print(f"Knowledge base written to {KNOWLEDGE_PATH}")
