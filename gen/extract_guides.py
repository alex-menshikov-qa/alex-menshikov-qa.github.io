"""Extract the genre guide and the LQA checklists from xlsx: rows -> JSON, images -> one stitched strip per row.
Usage: python3 -I extract_guides.py <genre.xlsx> <lqa.xlsx> <site dir>
"""
import sys, io, json, re, pathlib
import openpyxl
from PIL import Image

GENRE, LQA, SITE = map(pathlib.Path, sys.argv[1:4])
W = 1200          # strip width, px
GAP = 0           # tiles touch; positions are exact

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]

def clean(v):
    if v is None:
        return ""
    s = str(v).replace("\r", "").replace(" ", " ")
    return "\n".join(l.rstrip() for l in s.split("\n")).strip()

def sheet_rows(ws, header_row=None):
    imgs = {}
    for im in ws._images:
        a = im.anchor._from
        imgs.setdefault(a.row + 1, []).append((a.col, a.rowOff, im))
    # merged vertical ranges in column A: rows below the first belong to it
    owner = {}
    for m in ws.merged_cells.ranges:
        if m.min_col == 1 and m.max_row > m.min_row:
            for r in range(m.min_row + 1, m.max_row + 1):
                owner[r] = m.min_row
    rows = []
    for r in range(1, ws.max_row + 1):
        if r == header_row:
            continue
        cells = [clean(ws.cell(r, c).value) for c in range(1, min(ws.max_column, 12) + 1)]
        zone, text, extra = cells[0], cells[1] if len(cells) > 1 else "", [x for x in cells[2:] if x]
        im = [x[2] for x in sorted(imgs.get(r, []), key=lambda t: (t[0], t[1]))]
        if not (zone or text or extra or im):
            continue
        rows.append(dict(r=r, zone=zone, text=text, extra=extra, imgs=im, owner=owner.get(r)))
    return rows

def strip(images, out):
    tiles, ims = [], []
    for im in images:
        data = im._data()
        p = Image.open(io.BytesIO(data)).convert("RGB")
        if p.width > W:
            p = p.resize((W, round(p.height * W / p.width)), Image.LANCZOS)
        ims.append(p)
    H = sum(p.height for p in ims)
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    y = 0
    for p in ims:
        x = (W - p.width) // 2
        canvas.paste(p, (x, y))
        tiles.append(dict(y=y, h=p.height, w=p.width))
        y += p.height
    canvas.save(out, quality=80, optimize=True, progressive=True)
    return dict(h=H, tiles=tiles)

def build(path, kind, header_rows):
    wb = openpyxl.load_workbook(path)
    imgdir = SITE / "img" / kind
    imgdir.mkdir(parents=True, exist_ok=True)
    sheets = []
    for si, ws in enumerate(wb):
        rows = sheet_rows(ws, header_rows.get(ws.title))
        intro, zones = [], []
        for row in rows:
            if row["owner"] and zones:            # merged continuation (RPG character creation)
                zones[-1]["imgs"] += row["imgs"]
                if row["text"]: zones[-1]["text"] += "\n\n" + row["text"]
                continue
            if not row["zone"]:
                if not zones:                      # sheet intro / note before the first zone
                    intro.append(dict(text="\n\n".join([row["text"]] + row["extra"]).strip(), imgs=row["imgs"]))
                else:                              # continuation of the previous zone
                    zones[-1]["text"] += ("\n\n" + row["text"]) if row["text"] else ""
                    zones[-1]["extra"] += row["extra"]
                    zones[-1]["imgs"] += row["imgs"]
                continue
            if row["r"] == 1 and not row["text"] and not row["imgs"]:   # genre description in A1
                intro.append(dict(text=row["zone"], imgs=[]))
                continue
            zones.append(dict(zone=row["zone"], text=row["text"], extra=row["extra"], imgs=row["imgs"]))
        sid = f"{si+1:02d}-{slug(ws.title)}"
        out_zones = []
        for zi, z in enumerate(zones):
            st = None
            if z["imgs"]:
                fn = f"{sid}-{zi+1:02d}.jpg"
                st = strip(z["imgs"], imgdir / fn); st["file"] = f"img/{kind}/{fn}"
            out_zones.append(dict(zone=z["zone"], text=z["text"], extra=z["extra"], strip=st))
        out_intro = []
        for ii, it in enumerate(intro):
            st = None
            if it["imgs"]:
                fn = f"{sid}-intro{ii+1}.jpg"
                st = strip(it["imgs"], imgdir / fn); st["file"] = f"img/{kind}/{fn}"
            out_intro.append(dict(text=it["text"], strip=st))
        sheets.append(dict(title=ws.title, id=slug(ws.title), intro=out_intro, zones=out_zones))
        print(kind, ws.title, len(out_zones), "zones", sum(len(z["strip"]["tiles"]) for z in out_zones if z["strip"]) + sum(len(i["strip"]["tiles"]) for i in out_intro if i["strip"]), "images")
    return sheets

data = dict(genre=build(GENRE, "guide", {}), lqa=build(LQA, "lqa", {"Rome Test Plan (Content)": 1}))
(pathlib.Path(__file__).resolve().parent / "guides.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
