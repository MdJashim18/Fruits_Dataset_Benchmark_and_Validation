from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True
ROOT = Path(__file__).resolve().parent
OUTDIR = ROOT / "review_sheets"
assert not OUTDIR.exists(), "review_sheets already exists"
OUTDIR.mkdir()

d = pd.read_csv(ROOT / "recovery_scan_all.csv")
d["flat"] = d["bottom_flat_fraction"] > 0.02
c = d["qtable_sig"] == "c73b79bf"

groups = {
    "A_outside_flat": d[(~c) & d["flat"]],
    "B_recovered_flat": d[c & d["flat"]].sample(60, random_state=1),
    "C_recovered_noflat": d[c & (~d["flat"])].sample(40, random_state=1),
}

COLS, ROWS, CELL_W, CELL_H, THUMB = 5, 4, 320, 340, 300
per_sheet = COLS * ROWS
records = []

for gname, g in groups.items():
    g = g.reset_index(drop=True)
    for s in range(0, len(g), per_sheet):
        chunk = g.iloc[s:s + per_sheet]
        sheet_no = s // per_sheet + 1
        sheet = Image.new("RGB", (COLS * CELL_W, ROWS * CELL_H), "white")
        draw = ImageDraw.Draw(sheet)
        for k, (_, row) in enumerate(chunk.iterrows()):
            x, y = (k % COLS) * CELL_W, (k // COLS) * CELL_H
            try:
                with Image.open(ROOT / row["relative_path"]) as im:
                    im.draft("RGB", (THUMB * 2, THUMB * 2))
                    im = im.convert("RGB")
                    im.thumbnail((THUMB, THUMB))
                    sheet.paste(im, (x + 10, y + 30))
            except Exception:
                draw.text((x + 10, y + 100), "OPEN ERROR", fill="red")
            tag = f"{gname[0]}{sheet_no}-{k + 1:02d}  flat={row['bottom_flat_fraction']:.2f}"
            draw.text((x + 10, y + 8), tag, fill="black")
            records.append({
                "id": f"{gname[0]}{sheet_no}-{k + 1:02d}",
                "group": gname,
                "relative_path": row["relative_path"],
                "bottom_flat_fraction": row["bottom_flat_fraction"],
                "visual_result": "",
            })
        sheet.save(OUTDIR / f"{gname}_sheet{sheet_no}.jpg", quality=85)

pd.DataFrame(records).to_csv(OUTDIR / "review_list.csv", index=False, encoding="utf-8")
print("sheets saved in", OUTDIR)
print("images to review:", len(records))