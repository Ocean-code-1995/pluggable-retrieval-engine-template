import re
from hashlib import blake2b


class Local:
    def __init__(self, s):
        self.s = s

    def run(self, texts, query):
        rows = []
        for t in texts:
            words = re.findall(r"\w+", t.casefold())
            if not words or len(words) > self.s.max_tokens:
                raise ValueError("invalid_token_count")
            v = [0.0] * self.s.dimension
            for word in words:
                v[
                    int.from_bytes(blake2b(word.encode(), digest_size=8).digest())
                    % len(v)
                ] += 1
            rows.append({"dense": v})
        return rows
