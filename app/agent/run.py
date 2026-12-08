import argparse
import json
import time
from datetime import date
from pathlib import Path

from app.agent.graph import build_graph, load_text

META = Path("data/metadata.jsonl")
OUT = Path("data/digests")


def read_meta():
    return [json.loads(l) for l in META.read_text(encoding="utf-8").splitlines() if l.strip()]


def process(records):
    graph = build_graph()
    parts = []
    for rec in records:
        print("Processing", rec["id"], rec["title"][:60])
        state = graph.invoke({"record": rec, "text": load_text(rec)})
        parts.append(state["digest"])
        time.sleep(10)  # free-tier quota ke liye
    return "\n\n---\n\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", type=int, default=0, help="process N newest already-indexed circulars")
    ap.add_argument("--new", action="store_true", help="download + index new circulars, then process them")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--email", action="store_true", help="email the digest")
    args = ap.parse_args()

    if args.new:
        from app.index.add_docs import add_records
        from app.ingest import sebi

        before = {r["id"] for r in read_meta()}
        sebi.main(limit=args.limit, pages=1)
        records = [r for r in read_meta() if r["id"] not in before]
        print(f"Indexed {add_records(records)} chunks from {len(records)} new circulars")
    elif args.demo:
        records = sorted(read_meta(), key=lambda r: r["date"] or "", reverse=True)[: args.demo]
    else:
        raise SystemExit("Use --demo N or --new")

    if not records:
        print("No new circulars.")
        return

    digest = process(records)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{date.today()}.md"
    path.write_text(digest, encoding="utf-8")
    print("\n" + digest + f"\n\nSaved to {path}")

    if args.email:
        from app.notify.email import send_email

        send_email(f"SEBI circular digest: {len(records)} new ({date.today()})", digest)
        print("Email sent.")


if __name__ == "__main__":
    main()