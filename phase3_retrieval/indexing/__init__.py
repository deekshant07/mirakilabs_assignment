
"""
Indexing Module
=======================

Hybrid indexing pipeline with dense + sparse embeddings.
"""

from pathlib import Path
import sys

# Ensure submodules are importable
INDEXING_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(INDEXING_DIR))
