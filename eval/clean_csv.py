import csv

DROP = [
    "What documentation should clients demand",
    "What is the restriction on total short positions",
    "How is the average repayment duration",
    "Who is eligible to chair",
    "What specific guidelines must be followed when allocating funds into international",
    "When must Stock Exchanges and Clearing Corporations enforce",
    "What entity is responsible for providing guidance on KYC",
    "When do the operational guidelines issued for Market Infrastructure",
    "What are the compliance verification requirements for an Asset Management Company",
    "What types of communications are exempted",
    "How many preceding years of financial data",
    "When do the operational guidelines and mandates outlined",
    "Under what conditions is a Research Analyst exempt",
    "By what deadline must stock exchanges, clearing corporations, and depositories",
    "Within how many days following the conclusion of the financial year",
]

ID_FIX = {
    "Within what timeframe must distribution proceeds": "94555|94557",
    "Can fund obligations be offset": "105616|101090",
    "Are verified risk and return metrics": "93321|101185",
    "Who must approve the financial information": "93835|93837",
    "What is the minimum investment threshold at the PAN level": "93401|93442|95676",
}

rows = list(csv.DictReader(open("eval/questions_hard.csv", encoding="utf-8")))
used_drop, used_fix, out = set(), set(), []

for r in rows:
    q = r["question"]
    d = next((p for p in DROP if q.startswith(p)), None)
    if d:
        used_drop.add(d)
        continue
    f = next((p for p in ID_FIX if q.startswith(p)), None)
    if f:
        r["expected_circular_id"] = ID_FIX[f]
        used_fix.add(f)
    out.append(r)

with open("eval/questions_final.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["question", "expected_circular_id", "answer_keyword"])
    w.writeheader()
    w.writerows(out)

print(f"Input: {len(rows)} | Kept: {len(out)} | Dropped: {len(rows) - len(out)}")
for p in DROP:
    if p not in used_drop:
        print("[no match] DROP:", p)
for p in ID_FIX:
    if p not in used_fix:
        print("[no match] ID_FIX:", p)