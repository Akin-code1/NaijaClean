"""Run once per size in a fresh process on macOS or Linux."""

import platform
import resource
import sys
import time

import pandas as pd

import naijaclean as nc

n = int(sys.argv[1])
df = pd.DataFrame(
    {
        "id": range(n),
        "phone": ["0803 456 7890", "bad"] * (n // 2),
        "state": "Lagos",
        "lga": "Ikeja",
        "amount": [f"₦{i:,}.50" for i in range(n)],
        "date": "31/12/2024",
    }
)
t = time.perf_counter()
r = nc.audit(df)
a = time.perf_counter()
result = nc.clean(df)
b = time.perf_counter()
assert r["invalid"]["phone"] == n // 2 and len(result) == n
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
    1048576 if sys.platform == "darwin" else 1024
)
print(f"| {n:,} | {a - t:.4f} | {b - a:.4f} | {rss:.1f} |")
print(platform.platform(), file=sys.stderr)
