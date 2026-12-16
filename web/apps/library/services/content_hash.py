"""
Deterministic hashes of retrievable content.

A hash covers the normalised text plus the metadata a retrieval record carries
(concept, section, type, sources). A future embedding index re-embeds a record
only when its hash changes or the embedding model version changes. Bump
HASH_VERSION when the hashing rule itself changes, so everything re-embeds once.
"""

import hashlib
import json

HASH_VERSION = "block-v1"


def normalize_text(text: str) -> str:
    return " ".join(text.split())


def content_hash(
    *,
    concept_id: str,
    heading_path: tuple[str, ...],
    block_type: str,
    source_ids: tuple[str, ...],
    text: str,
) -> str:
    payload = json.dumps(
        {
            "version": HASH_VERSION,
            "concept": concept_id,
            "section": list(heading_path),
            "type": block_type,
            "sources": sorted(source_ids),
            "text": normalize_text(text),
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
