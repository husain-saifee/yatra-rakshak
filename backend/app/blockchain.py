import hashlib
import json
from datetime import datetime, timezone
from typing import List, Dict, Any


class Blockchain:
    """Lightweight tamper-evident hash chain for Tourist Digital IDs."""

    def __init__(self):
        self.chain: List[Dict[str, Any]] = []
        self.add_block(data={"proof": "genesis_block"}, previous_hash="0")

    def __repr__(self):
        return f"Blockchain with {len(self.chain)} blocks."

    @staticmethod
    def hash(block: Dict[str, Any]) -> str:
        """Create a deterministic SHA-256 hash of a block."""
        block_string = json.dumps(block, sort_keys=True).encode("utf-8")
        return hashlib.sha256(block_string).hexdigest()

    def get_last_block(self) -> Dict[str, Any]:
        return self.chain[-1]

    def add_block(self, data: Dict[str, Any], previous_hash: str | None = None) -> Dict[str, Any]:
        block = {
            "id": len(self.chain) + 1,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": data,
            "previous_hash": previous_hash or self.hash(self.get_last_block()),
        }
        self.chain.append(block)
        return block

    def is_chain_valid(self) -> bool:
        return self.verify_chain(self.chain)

    @classmethod
    def verify_chain(cls, chain: List[Dict[str, Any]]) -> bool:
        """Verify integrity of a serialized hash chain."""
        if not chain or not isinstance(chain, list):
            return False
        for i in range(1, len(chain)):
            current_block = chain[i]
            previous_block = chain[i - 1]
            if current_block.get("previous_hash") != cls.hash(previous_block):
                return False
        return True
