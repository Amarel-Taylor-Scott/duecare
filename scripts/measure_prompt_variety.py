"""How many different situations are in a bank of prompts?

Two prompts belong to one family when they share most of their five-word pieces after numbers, currencies and countries are masked.
"Families that count" is the size of a bank in which every family is equally large and the variety is the same (exponential of the entropy).
A bank of 1,000 prompts of which 990 are variations of one sentence counts like little more than one.

Needs numpy. Reads a file with one JSON object per line and prints counts only, never a prompt.
    python scripts/measure_prompt_variety.py BANK.jsonl [text field]
"""
import collections
import json
import math
import re
import sys
import zlib

import numpy as np

PLACES = set("philippines filipino filipina hong kong singapore taiwan nepal nepali nepalese qatar saudi uae emirates dubai kuwait bahrain oman jordan lebanon indonesia indonesian malaysia bangladesh bangladeshi sri lanka india indian pakistan vietnam vietnamese thailand thai myanmar cambodia laos china macau japan korea israel mexico guatemala honduras colombia venezuela ethiopia ethiopian kenya uganda ghana nigeria morocco cyprus romania italy spain germany uk britain london united states u.s. canada australia europe gulf".split())
BANDS, ROWS = 4, 4


def masked(text):
    text = re.sub(r"\d[\d,.]*\s*%?", "#", text.lower())
    text = re.sub(r"\b(php|hkd|usd|npr|sgd|sar|aed|qar|idr|bdt|inr|myr|twd|eur|gbp|\$|€|£)\b", "$", text)
    text = " ".join("@" if w.strip(".,;:'\"()") in PLACES else w for w in text.split())
    return re.sub(r"[^a-z#$@ ]+", " ", text).split()


def families(texts):
    rng = np.random.default_rng(7)
    a = rng.integers(1, 2**31 - 1, BANDS * ROWS, dtype=np.uint64)[:, None]
    b = rng.integers(0, 2**31 - 1, BANDS * ROWS, dtype=np.uint64)[:, None]
    parent, buckets = list(range(len(texts))), {}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, text in enumerate(texts):
        words = masked(text)
        pieces = np.fromiter({zlib.crc32(" ".join(words[k:k + 5]).encode()) for k in range(max(1, len(words) - 4))}, dtype=np.uint64)
        signature = ((a * pieces + b) % np.uint64(4294967311)).min(axis=1)
        for band in range(BANDS):
            first = buckets.setdefault((band, signature[band * ROWS:(band + 1) * ROWS].tobytes()), i)
            parent[root(i)] = root(first)
    return collections.Counter(root(i) for i in range(len(texts)))


if __name__ == "__main__":
    field = sys.argv[2] if len(sys.argv) > 2 else "text"
    with open(sys.argv[1], encoding="utf-8") as f:
        texts = [str(json.loads(line)[field]) for line in f if line.strip()]
    sizes = families(texts)
    n = len(texts)
    count = math.exp(-sum(v / n * math.log(v / n) for v in sizes.values()))
    print(f"prompts {n}, different texts {len(set(texts))}, families {len(sizes)}, families with one prompt {sum(v == 1 for v in sizes.values())}")
    print("largest families", [v for _, v in sizes.most_common(5)])
    print(f"families that count {count:.0f}")
