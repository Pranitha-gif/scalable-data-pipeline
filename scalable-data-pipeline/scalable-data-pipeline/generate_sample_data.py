"""Generate sample CSVs (with some bad rows) to try the pipeline."""
import csv
import random
import sys
from datetime import date, timedelta

rows_per_file = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
files = int(sys.argv[2]) if len(sys.argv) > 2 else 3
names = ["alice smith", "bob jones", "carol white", "dave brown", "eve black"]

for f in range(files):
    with open(f"data/input/sales_{f + 1}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "name", "amount", "date"])
        for i in range(rows_per_file):
            rid = f * rows_per_file + i + 1
            d = date(2026, 1, 1) + timedelta(days=random.randint(0, 300))
            row = [rid, random.choice(names), round(random.uniform(5, 5000), 2), d]
            if random.random() < 0.01:  # ~1% bad rows
                row[random.choice([1, 2, 3])] = ""
            w.writerow(row)
print(f"Generated {files} files x {rows_per_file} rows in data/input/")
