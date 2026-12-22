"""Builds the sculpted models: Luau data modules for the game, and preview files.

    python build.py                 # every model
    python build.py Gary --preview /tmp/render/models   # one model, plus a preview JSON

Needs the packages in requirements.txt.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import guards  # noqa: E402
import props_gallery  # noqa: E402
import props_hall  # noqa: E402
import props_merch  # noqa: E402
import props_misc  # noqa: E402
import props_plaza  # noqa: E402
import props_shop  # noqa: E402
import props_street  # noqa: E402
import props_town  # noqa: E402
import props_vault  # noqa: E402
import props_staff  # noqa: E402
import props_staff2  # noqa: E402
import props_stinky  # noqa: E402
import props_cellar  # noqa: E402
import props_security  # noqa: E402
import props_facade  # noqa: E402
import props_roadworks  # noqa: E402
import props_banners  # noqa: E402
import props_catwalk  # noqa: E402
import props_portico  # noqa: E402
import props_skylights  # noqa: E402
import props_lantern  # noqa: E402
import props_doors  # noqa: E402
import props_windows  # noqa: E402
import props_shop2  # noqa: E402
import props_signs  # noqa: E402
import props_street2  # noqa: E402
import props_diner  # noqa: E402
import props_buildings  # noqa: E402
import props_cinema  # noqa: E402
import props_townhall  # noqa: E402
import props_extras  # noqa: E402
import props_skyline  # noqa: E402
import props_factory  # noqa: E402
import props_statues  # noqa: E402
import props_yard  # noqa: E402
import props_bunker  # noqa: E402
import props_rooftop  # noqa: E402
import props_ceiling  # noqa: E402
import props_rotunda  # noqa: E402
import props_wing  # noqa: E402
import props_giants  # noqa: E402
import props_tomb  # noqa: E402
import props_armoury  # noqa: E402
import props_moon  # noqa: E402
import crew  # noqa: E402
from mesher import build_part, pack, stats, unpack_preview  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_DIR = os.path.join(REPO, "src", "server", "World", "Meshes")

# every model: name -> (sculpt function, the file it is sculpted in)
MODELS = {g.name: ((lambda g=g: guards.sculpt(g)), "guards.py") for g in guards.CAST}
for module in (props_shop, props_hall, props_merch, props_misc, props_gallery, props_vault, props_street, props_town, props_plaza, props_yard, props_staff, props_staff2, props_stinky, props_cellar, props_security, props_facade, props_roadworks, props_banners, props_catwalk, props_portico, props_skylights, props_lantern, props_doors, props_windows, props_shop2, props_signs, props_street2, props_diner, props_buildings, props_cinema, props_townhall, props_extras, props_skyline, props_factory, props_statues, props_bunker, props_rooftop, props_ceiling, props_rotunda, props_wing, props_giants, props_tomb, props_armoury, props_moon, crew):
    for model_name, fn in module.MODELS.items():
        MODELS[model_name] = (fn, os.path.basename(module.__file__))


def build(name: str, preview_dir: str | None):
    t0 = time.time()
    sc = MODELS[name][0]()
    parts_out, preview = [], []
    total_tris = total_bytes = 0
    for part in sc.parts.values():
        t = time.time()
        m = build_part(part)
        centre, data, raw = pack(m)
        total_tris += len(m.faces)
        total_bytes += len(data)
        print(f"  {part.name:<11} {stats(m):<26} {len(data) / 1024:6.1f} KB  {time.time() - t:5.1f}s")
        parts_out.append((part, centre, data))
        if preview_dir:
            v, n = unpack_preview(m)
            preview.append(
                {
                    "name": part.name,
                    "c": list(part.color),
                    "m": part.material,
                    "r": part.reflectance,
                    "t": part.transparency,
                    "v": [round(float(x), 4) for x in v.ravel()],
                    "n": [round(float(x), 3) for x in n.ravel()],
                    "i": [int(x) for x in m.faces.ravel()],
                }
            )
    print(f"{name}: {len(parts_out)} parts, {total_tris} triangles, {total_bytes / 1024:.0f} KB, {time.time() - t0:.1f}s")
    if preview_dir:
        os.makedirs(preview_dir, exist_ok=True)
        with open(os.path.join(preview_dir, name + ".json"), "w") as f:
            json.dump({"parts": preview, "anchors": sc.anchors}, f)
    return sc, parts_out


def _num(x: float) -> str:
    s = f"{float(x):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _nums(xs) -> str:
    return "{ " + ", ".join(_num(x) for x in xs) + " }"


# Studio won't let a plugin (Rojo) write a script much past 200,000 characters, so the packed
# meshes are spread over several data modules next to the model's own module.
MAX_FILE = 150_000
MAX_PIECE = 120_000


def write_luau(name: str, sc, parts_out, source: str):
    folder = os.path.join(OUT_DIR, name)
    old_single = os.path.join(OUT_DIR, name + ".luau")
    if os.path.exists(old_single):
        os.remove(old_single)
    if os.path.isdir(folder):
        for f in os.listdir(folder):
            os.remove(os.path.join(folder, f))
    os.makedirs(folder, exist_ok=True)

    # split each part's text into pieces, then pack the pieces into data files
    files: list[list[tuple[str, str]]] = [[]]
    sizes = [0]
    piece_counts = {}
    for part, _centre, data in parts_out:
        pieces = [data[i : i + MAX_PIECE] for i in range(0, len(data), MAX_PIECE)] or [""]
        piece_counts[part.name] = len(pieces)
        for n, piece in enumerate(pieces, 1):
            if sizes[-1] + len(piece) > MAX_FILE and files[-1]:
                files.append([])
                sizes.append(0)
            files[-1].append((f"{part.name}#{n}", piece))
            sizes[-1] += len(piece)
    header = [
        "--!strict",
        f"-- Packed meshes for {name}. Generated by tools/sculpt/build.py: don't edit by hand.",
        "",
    ]
    for i, entries in enumerate(files, 1):
        lines = header + ["local data: { [string]: string } = {"]
        for key, piece in entries:
            lines.append(f'\t["{key}"] = "{piece}",')
        lines += ["}", "", "return data", ""]
        with open(os.path.join(folder, f"Data{i}.luau"), "w") as f:
            f.write("\n".join(lines))

    lines = [
        "--!strict",
        f"-- {name}, sculpted in tools/sculpt/{source}. Generated by tools/sculpt/build.py: change the sculpt",
        "-- and build again rather than editing this file. The packed meshes are in the Data modules.",
        "",
        "local MeshKit = require(script.Parent.Parent.MeshKit)",
        "",
        "local pieces: { [string]: string } = {}",
    ]
    for i in range(1, len(files) + 1):
        lines += [f"for key, text in require(script.Data{i}) do", "\tpieces[key] = text", "end"]
    lines += [
        "",
        "local function packed(part: string, count: number): string",
        "\tlocal out = {}",
        "\tfor i = 1, count do",
        '\t\ttable.insert(out, pieces[`{part}#{i}`])',
        "\tend",
        '\treturn table.concat(out)',
        "end",
        "",
        "local model: MeshKit.ModelData = {",
        f'\tname = "{name}",',
        "\tparts = {",
    ]
    for part, _centre, _data in parts_out:
        lines += [
            "\t\t{",
            f'\t\t\tname = "{part.name}",',
            f"\t\t\tcolor = {_nums(part.color)},",
            f'\t\t\tmaterial = "{part.material}",',
            f"\t\t\treflectance = {_num(part.reflectance)},",
            *([f"\t\t\ttransparency = {_num(part.transparency)},"] if part.transparency > 0 else []),
            f'\t\t\tdata = packed("{part.name}", {piece_counts[part.name]}),',
            "\t\t},",
        ]
    if not sc.anchors:
        lines += ["\t},", "\tanchors = {},"]  # written the way StyLua would leave it
    else:
        lines += ["\t},", "\tanchors = {"]
        for key, a in sc.anchors.items():
            fields = [f"pos = {_nums(a['pos'])}", f"look = {_nums(a['look'])}", f"up = {_nums(a['up'])}"]
            if "size" in a:
                fields.append(f"size = {_nums(a['size'])}")
            lines.append(f"\t\t{key} = {{ " + ", ".join(fields) + " },")
        lines += ["\t},"]
    lines += ["}", "", "return model", ""]
    with open(os.path.join(folder, "init.luau"), "w") as f:
        f.write("\n".join(lines))
    total = sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder))
    biggest = max(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder))
    print(f"  wrote {os.path.relpath(folder, REPO)}/ ({len(files) + 1} modules, {total / 1024:.0f} KB, largest {biggest / 1024:.0f} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--preview")
    ap.add_argument("--no-luau", action="store_true")
    args = ap.parse_args()
    for name in args.names or list(MODELS):
        sc, parts_out = build(name, args.preview)
        if not args.no_luau:
            write_luau(name, sc, parts_out, MODELS[name][1])


if __name__ == "__main__":
    main()
