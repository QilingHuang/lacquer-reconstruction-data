"""Check downloads and validate the study counts with the Python standard library."""
from pathlib import Path
from collections import Counter
from csv import DictReader
from hashlib import sha256
from io import StringIO
from zipfile import ZipFile
from statistics import mean

root = Path(__file__).resolve().parent

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_table(data):
    return list(DictReader(StringIO(data.decode("utf-8-sig"))))

def verify():
    for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        target, name = line.split("  ", 1)
        require(sha256((root / name).read_bytes()).hexdigest() == target, name)
    names = ("Analysis.zip", "Examples-A.zip", "Examples-B.zip")
    with ZipFile(root / names[0]) as z:
        sums = z.read("SHA256SUMS.txt").decode("utf-8-sig").splitlines()
        manifest = {name: h for h, name in (line.split("  ", 1) for line in sums)}
        require(z.read("paired/domain/deposit/archive.csv") == (root / "Training-inventory.csv").read_bytes(), "Training inventory")
        rows = {r["id"]: r for r in read_table((root / "Measurements.csv").read_bytes())}
        require(len(rows) == 209, "Measurements")
        require({r["Identifier"] for r in read_table((root/"Sources.csv").read_bytes()) if r["Record_set"] == "Study"} == set(rows), "Source IDs")
        require({n.split("/")[-1][:-4] for n in z.namelist() if n.startswith("paired/masks/")} == set(rows), "Mask IDs")
        arms = {"untouched": "untouched", "native": "lama", "no_texture": "corrected",
                "native_t": "direct_patch", "no_diff_t": "patch", "archive": "learned"}
        raw = {(r["id"], r["arm"]): r for name in ("registered", "pixel audit")
               for r in read_table(z.read("analysis/" + name + ".csv"))}
        for k, row in rows.items():
            for a, label in arms.items():
                for m, suffix in (("seam", "boundary"), ("texture", "texture"), ("sobel", "gradient")):
                    require(row[label+"_"+suffix] == raw[k, a][m], k+" "+label+" "+suffix)
            require(row["mask_sha256"] == raw[k, "untouched"]["mask_sha"], k+" mask")
    seen = set()
    for name in names:
        with ZipFile(root / name) as z:
            for path in z.namelist():
                require(path not in seen, "Duplicate "+path)
                seen.add(path)
                if path != "SHA256SUMS.txt":
                    require(sha256(z.read(path)).hexdigest() == manifest[path], path)
    require(seen == set(manifest) | {"SHA256SUMS.txt"}, "Incomplete archive")
    require(Counter(r["split"] for r in rows.values()) == {"dev": 52, "check": 157}, "Split")
    check = [r for r in rows.values() if r["split"] == "check"]
    def sign(d):
        return 1 if d > 1e-9 else -1 if d < -1e-9 else 0
    for r in check:
        diffs = [sign(float(r["patch_"+s]) - float(r["learned_"+s])) for s in ("texture", "gradient")]
        require(int(r["original_opposite"]) == int(diffs[0]*diffs[1] == -1), r["id"])
    counts = [sum(int(r[n+"_opposite"]) for r in check) for n in ("original","matched_near","matched_far")]
    require(counts == [77, 55, 58], "Rankings")
    print("Verified", len(seen), "archived files and the records for", len(rows), "photographs.")
    print("Opposite rankings among 157 internal checks (original, matched near, matched far)", *counts)
    for a in arms.values():
        print(a, *(round(mean(float(r[a+"_"+m]) for r in check), 3) for m in ("boundary","texture","gradient")))

if __name__ == "__main__":
    verify()
