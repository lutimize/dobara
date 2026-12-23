"""CORD v2 (Park et al., 2019, CC BY 4.0) from its official Hugging Face page, turned into our layout.

  python data/get_cord.py        needs: huggingface_hub, pyarrow

dev = the first 20 validation receipts, test = all 100 test receipts. The images are not kept in this repository.
"""
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from dobara.parse import money  # noqa: E402

LABELS = {"subtotal": ("sub_total", "subtotal_price"), "tax": ("sub_total", "tax_price"), "total": ("total", "total_price"),
          "cash": ("total", "cashprice"), "change": ("total", "changeprice")}


def main():
    import pyarrow.parquet as pq
    from huggingface_hub import snapshot_download
    from PIL import Image
    folder = Path(snapshot_download("naver-clova-ix/cord-v2", repo_type="dataset", allow_patterns=["data/test*", "data/validation*"]))
    for split, source, limit in (("dev", "validation", 20), ("test", "test", None)):
        out = HERE / "cord" / split
        out.mkdir(parents=True, exist_ok=True)
        rows = []
        for path in sorted(folder.glob(f"data/{source}-*.parquet")):
            rows += pq.read_table(path).to_pylist()
        truth, skipped = [], 0
        for i, row in enumerate(rows[:limit]):
            parsed = json.loads(row["ground_truth"])["gt_parse"]
            fields = {}
            for name, (group, label) in LABELS.items():
                block = parsed.get(group)
                value = block.get(label) if isinstance(block, dict) else None
                if value is None:
                    continue
                amount = money(value) if isinstance(value, str) else None
                if amount is None:
                    skipped += 1  # several amounts under one label, or not one amount
                else:
                    fields[name] = abs(amount)
            Image.open(io.BytesIO(row["image"]["bytes"])).convert("RGB").save(out / f"{i:03d}.png")
            truth.append({"path": f"data/cord/{split}/{i:03d}.png", "condition": "receipt", "fields": fields})
        (out / "truth.json").write_text(json.dumps(truth, indent=1), encoding="utf-8")
        print(split, len(truth), "receipts,", sum(len(t["fields"]) for t in truth), "labelled amounts,", skipped, "labels left out")


if __name__ == "__main__":
    main()
