from __future__ import annotations

from typing import Any


def get_source_registry() -> list[dict[str, Any]]:
    return [
        {
            "source_id": "demo",
            "name": "Demo company registry",
            "type": "local-demo-data",
            "status": "available",
            "legal_notes": [
                "Synthetic local data only.",
                "No external register scraping is performed in v0.1.",
            ],
        },
        {
            "source_id": "user_upload",
            "name": "User-provided document",
            "type": "uploaded-document",
            "status": "available",
            "legal_notes": [
                "Users are responsible for ensuring they may access and analyse uploaded material.",
                "Uploaded documents are stored locally in this MVP.",
            ],
        },
    ]
