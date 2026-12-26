import os
def get_api_key(n, d=""): return os.environ.get(n, d).strip()
