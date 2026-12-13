"""Check public links, numerical totals and the generated report without network access."""

import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "output/pdf/informe-dctc.pdf"
BASE = "https://github.com/PolloXDDD/D-CTC"
LINK = re.compile(r"(?:!)?\[[^\]\n]*\]\(([^ )]+)\)")


def check_path(origin, raw):
    url = urlparse(raw)
    if url.scheme or not url.path:
        for prefix in (BASE + "/blob/main/", BASE + "/tree/main/"):
            if raw.startswith(prefix):
                check_path(ROOT, raw[len(prefix) :])
        return
    dest = (origin / unquote(url.path)).resolve()
    if not dest.is_relative_to(ROOT) or not dest.exists():
        raise ValueError((origin, raw, "target absent"))


def verify():
    for filename in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in filename.relative_to(ROOT).parts):
            continue
        for link in LINK.findall(filename.read_text()):
            check_path(filename.parent, link)
    reader = PdfReader(DOC)
    pages = [page.extract_text() for page in reader.pages]
    assert len(pages) == 20 and len(reader.outline) == 20
    with (ROOT / "results/all-jobs.csv").open() as f:
        jobs = list(csv.DictReader(f))
    numbers = [
        len(jobs),
        sum(int(r["shots"]) for r in jobs),
        sum(int(r["qpu_seconds"]) for r in jobs),
    ]
    ledger = " ".join(pages[-1].split())
    for total in numbers:
        v = f"{total:,}".replace(",", " ")
        assert v in ledger and v in " ".join(pages[0].split())
    targets = []
    for i, page in enumerate(reader.pages):
        text = pages[i]
        assert len(text) > 580 and not any(
            x in text for x in ("\x00", "\ufffd", "None", "NoneType")
        )
        assert re.search(rf"{i + 1:02d}\s*/\s*20", text)
        for link in page.get("/Annots", []):
            obj = link.get_object()
            if obj.get("/Subtype") == "/Link":
                url = str(obj["/A"]["/URI"])
                assert url.startswith("https://")
                targets.append(url)
                check_path(ROOT, url)
    for job in jobs:
        assert ledger.count(job["job_id"]) == 1
        assert BASE + "/tree/main/" + job["folder"] in targets
    print(
        len(pages),
        "pages,",
        len(targets),
        "links,",
        len(jobs),
        "job rows. Local references and totals verified.",
    )


if __name__ == "__main__":
    verify()
