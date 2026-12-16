import hashlib
import json
from datetime import datetime
from typing import List, Dict, Any

class Blockchain:
    def __init__(self):
        self.chain: List[Dict[str, Any]] = []
        # Create the genesis block
        self.add_block(data={"proof": "genesis_block"}, previous_hash="0")

    def __repr__(self):
        return f"Blockchain with {len(self.chain)} blocks."

    def hash(self, block: Dict[str, Any]) -> str:
        """Creates a SHA-256 hash of a Block."""
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def get_last_block(self) -> Dict[str, Any]:
        """Returns the last block in the chain."""
        return self.chain[-1]

    def add_block(self, data: Dict[str, Any], previous_hash: str = None) -> Dict[str, Any]:
        """
        Creates and adds a new block to the chain.
        :param data: The data to be stored in the block (e.g., registration details)
        :param previous_hash: The hash of the previous block (optional, calculated if not provided)
        :return: The newly created block
        """
        block = {
            'id': len(self.chain) + 1,
            'timestamp': str(datetime.utcnow()),
            'data': data,
            'previous_hash': previous_hash or self.hash(self.get_last_block()),
        }
        self.chain.append(block)
        return block

    def is_chain_valid(self) -> bool:
        """
        Determines if the blockchain is valid by checking hashes.
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            # Check if the previous_hash stored in the current block matches the actual hash of the previous block
            if current_block['previous_hash'] != self.hash(previous_block):
                return False

        return True     