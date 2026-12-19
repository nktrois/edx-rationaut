"""Compare RatioNaut with reference materials of known composition.

Data: T. Lam (2026), Zenodo 10.5281/zenodo.21299375, CC BY 4.0. Only the 128 central rows of
four maps are fetched (about 1.25 GB instead of 7.5 GB), each checked against a pinned SHA-256.
Glass values: certificate of NIST Standard Reference Material 621.
"""
import argparse
import hashlib
import itertools
import json
import sys
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edx import ROOT, np, plt
from calculs import prepare, rapport

DATA = ROOT/"public_data"
OUT = ROOT/"standards_output"
ROWS, WIDTH = (320, 448), 1024
MAPS = {
    "glass": ("SRM621_0p078", 2508, "2aac775431fc82b2d27430364e4b5ba92513e8e6f666f465cbf792dc867ffed1"),
    "wollastonite": ("Wol_0p078", 2421, "3560b3016404c21d0865ccdefd2277a3c0c2c3a6a9d32d1897715a94cb97e101"),
    "albite": ("albite_0p078", 2525, "b689939211f03e971dda639669d990bc0646f3df58fac50c8a1c23b5340e97b5"),
    "orthoclase": ("Ortho_0p078", 2097, "d7a893828fef3a2373462a45c38fcd2636ec7542bd36cc2c30cf08471ddca1f6")}

# Channel = 96 + 100 E(keV). Peak centre, then background windows on either side.
LINES = {"Na": (200, [(186, 189), (212, 215)]), "Al": (245, [(232, 235), (256, 259)]),
         "Si": (270, [(256, 259), (286, 291)]), "K": (427, [(412, 418), (438, 443)]),
         "Ca": (465, [(440, 447), (477, 484)])}
HALF = 8

# Certified mass percent of oxide, molar mass per cation.
GLASS = {"Si": (71.13, 60.084), "Ca": (10.71, 56.077), "Al": (2.76, 101.961/2),
         "K": (2.01, 94.196/2), "Na": (12.74, 61.979/2)}
# Element, reference mineral, ratio to Si in its ideal formula.
PAIRS = [("Ca", "wollastonite", 1), ("K", "orthoclase", 1/3), ("Al", "orthoclase", 1/3),
         ("Al", "albite", 1/3), ("Na", "albite", 1/3)]
# Other reasonable windows, to see how much the result depends on this choice.
OTHER = {"Ca": [[(477, 484)], [(441, 444), (480, 483)], [(475, 482)]], "K": [[(438, 443)], [(408, 415), (440, 446)]],
         "Al": [[(232, 235)], [(230, 233), (256, 258)]], "Na": [[(184, 188), (211, 213)]],
         "Si": [[(256, 258)], [(290, 300)]]}


def fetch(name, download):
    key, depth, sha = MAPS[name]
    path = DATA/f"standard_{key}.strip"
    first, last = (r*WIDTH*depth for r in ROWS)
    if not path.exists() and download:
        DATA.mkdir(exist_ok=True)
        request = urllib.request.Request(f"https://zenodo.org/api/records/21299375/files/{key}.raw/content",
                                         headers={"Range": f"bytes={first}-{last-1}"})
        part = path.with_suffix(".part")
        with urllib.request.urlopen(request, timeout=120) as src, part.open("wb") as dst:
            if src.status != 206:
                raise ValueError("partial download refused")
            while chunk := src.read(1 << 20):
                dst.write(chunk)
        part.replace(path)
    if not path.is_file() or path.stat().st_size != last-first:
        raise ValueError(f"{path.name} missing or incomplete, see --download")
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"{path.name} modified")
    return np.memmap(path, np.uint8, "r", shape=(ROWS[1]-ROWS[0], WIDTH, depth))


def windows(cube):
    """Per element: peak counts, background counts, factor between the two widths."""
    out = {}
    for e, (c, sides) in LINES.items():
        background = sum(cube[..., a:b+1].sum(2, dtype=np.int64) for a, b in sides)
        out[e] = (cube[..., c-HALF:c+HALF+1].sum(2, dtype=np.int64), background,
                  (2*HALF+1)/sum(b-a+1 for a, b in sides))
    return out


def maps(m, pair, block, net):
    return rapport(*(prepare(m[e][0], "B", block, 0, *(m[e][1:] if net else ())) for e in pair), 10, .35)


def whole(m, e, net):
    """Ratio to Si over the whole strip, with its relative counting uncertainty."""
    s, v = zip(*((p.sum()-net*k*f.sum(), p.sum()+net*k*k*f.sum()) for p, f, k in (m[e], m["Si"])))
    return s[0]/s[1], np.sqrt(v[0]/s[0]**2+v[1]/s[1]**2)


def spread(spectra, e, mineral, formula, true):
    def net(name, line, half, sides):
        s, c = spectra[name], LINES[line][0]
        return s[c-half:c+half+1].sum()-(2*half+1)*np.mean([s[i] for a, b in sides for i in range(a, b+1)])
    errors = []
    for half, p, q in itertools.product(range(5, 10), [LINES[e][1]]+OTHER[e], [LINES["Si"][1]]+OTHER["Si"]):
        r = [net(n, e, half, p)/net(n, "Si", half, q) for n in ("glass", mineral)]
        errors.append(100*(r[0]/r[1]*formula/true-1))
    return [round(float(min(errors)), 1), round(float(max(errors)), 1), len(errors)]


def figure(result, z, words, name):
    dark, ink, soft, red = "#14100f", "#f4efe9", "#a9a29b", "#d9573a"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.4, 4.9), facecolor=dark, width_ratios=[1.05, 1])
    fig.subplots_adjust(left=.035, right=.965, top=.78, bottom=.16, wspace=.12)
    pair = result["composition"][0]
    values = [pair["certified"], pair["net"], pair["raw"]]
    left.barh([2, 1, 0], values, color=[soft, red, "#5b4a45"], height=.62)
    left.set_xlim(0, .205)
    for y, v, label in zip([2, 1, 0], values, words["bars"]):
        left.text(.004, y, label, va="center", fontsize=14, color=dark if y == 2 else "white", weight="bold")
        left.text(v+.003, y, words["number"](v), va="center", fontsize=17, color=ink, weight="bold")
    edges = np.linspace(-4, 4, 33)
    right.hist(z, edges, density=True, color=red)
    t = np.linspace(-4, 4, 300)
    right.plot(t, np.exp(-t*t/2)/np.sqrt(2*np.pi), color=ink, lw=2.5)
    right.set_xticks([-2, 0, 2], ["−2 u", "0", "+2 u"], fontsize=13, color=soft)
    left.set_xticks([])
    for ax, title in zip((left, right), words["titles"]):
        ax.set_facecolor(dark)
        ax.set_yticks([])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
        ax.set_title(title, loc="left", fontsize=16, color=ink, weight="bold", pad=16)
    fig.savefig(OUT/name, dpi=130, facecolor=dark)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    download = parser.parse_args().download
    OUT.mkdir(exist_ok=True)
    data, spectra = {}, {}
    for name in MAPS:
        cube = fetch(name, download)
        data[name], spectra[name] = windows(cube), cube.sum((0, 1), dtype=np.int64).astype(float)
    result = {"precision": [], "composition": []}
    for name, block, net in itertools.product(("glass", "wollastonite"), (4, 8, 16, 32), (True, False)):
        o = maps(data[name], ("Ca", "Si"), block, net)
        ok = o["valide"]
        z = (o["ratio"][ok]-whole(data[name], "Ca", net)[0])/o["u"][ok]
        result["precision"].append(dict(
            map=name, block=block, background_removed=net, blocks=int(ok.sum()), usable=round(float(ok.mean()), 3),
            observed_over_predicted=round(float(o["ratio"][ok].std(ddof=1)/np.sqrt(np.mean(o["u"][ok]**2))), 3),
            within_2u=round(float(np.mean(abs(z) < 1.96)), 3)))
        if (name, block, net) == ("glass", 8, True):
            shown = z
    silicon = GLASS["Si"][0]/GLASS["Si"][1]
    for e, mineral, formula in PAIRS:
        true = GLASS[e][0]/GLASS[e][1]/silicon
        row = dict(ratio=f"{e}/Si", reference=mineral, certified=round(true, 4))
        for net in (True, False):
            (g, ug), (m, um) = whole(data["glass"], e, net), whole(data[mineral], e, net)
            label = "net" if net else "raw"
            row[label] = round(float(g/m*formula), 4)
            row[label+"_u"] = round(float(g/m*formula*np.hypot(ug, um)), 4)
            row[label+"_error_percent"] = round(float(100*(g/m*formula/true-1)), 1)
        row["net_error_range_other_windows"] = spread(spectra, e, mineral, formula, true)
        result["composition"].append(row)
    (OUT/"standards.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    figure(result, shown, dict(titles=["Ca/Si atoms in a NIST glass", "Spread between blocks: announced (line), real (bars)"],
                               bars=["Certified", "Background removed", "Background left in"],
                               number=lambda v: f"{v:.3f}"), "standard.png")
    figure(result, shown, dict(titles=["Atomes Ca/Si dans un verre du NIST", "Écart entre blocs : annoncé (ligne), réel (barres)"],
                               bars=["Certifié", "Fond retiré", "Fond laissé"],
                               number=lambda v: f"{v:.3f}".replace(".", ",")), "standard.fr.png")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
