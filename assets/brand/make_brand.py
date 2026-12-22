# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Draw the README banner, finding cards and a bar chart from a spec, in five languages.

Purpose
-------
Draws every picture of the README from the repository's own data files: ``output/calibration.json`` (the floors),
``analysis/v3_disjoint_ci.json`` (the firing rates), ``docs/audit-receipts.md`` (the audited systems) and, for the two
parity p-values that no script of the repository computes, the sealed paper itself
(``docs/paper/paper-final-en.docx``); no number is typed by hand. Claim map ("no picture without a claim"): banner and
card 1, the floor of the score term of the d = 32 hash embedder on pure resampling, in days of recency decay; card 2, the
rate at which a threshold of one importance point fires on pure resampling, per disjoint pair partition; card 3, the
same floor for the semantic encoder; card 4, how many of the audited systems state their gate in units of their own
instrument's floor; the chart, the floors of the three instruments against one day of decay.

Inputs
------
``SPEC`` (see ``KIT.md``): per-language texts, a ``facts()`` callable, four cards, one chart.

Outputs
-------
``banner-<lang>-<theme>.svg``, ``cards-<lang>-<theme>.svg``, ``chart-<lang>-<theme>.svg`` for the
languages en, pt-BR, es, it, he and the themes light, dark.

How to run
----------
``python3 assets/brand/make_brand.py`` from the repository root (standard library only).

Status
------
Presentation of results already registered; nothing here is an analysis.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765. https://github.com/ulissesflores/noisy-tv-measurement-channel
"""

# ruff: noqa: E501

from __future__ import annotations

from html import escape
from pathlib import Path

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
LANGS = ("en", "pt-BR", "es", "it", "he")
MARKS = {
    "en": dict(rtl=False, thousands=",", decimal="."),
    "pt-BR": dict(rtl=False, thousands=".", decimal=","),
    "es": dict(rtl=False, thousands=".", decimal=","),
    "it": dict(rtl=False, thousands=".", decimal=","),
    "he": dict(rtl=True, thousands=",", decimal="."),
}
THEMES = {
    "dark": dict(
        bg="#0f1115",
        panel="#171a21",
        line="#343b47",
        ink="#e6e8ec",
        mute="#a3acb9",
        acc="#fb923c",
        on_acc="#2a1203",
        neg="#60a5fa",
        flat="#7b8696",
    ),
    "light": dict(
        bg="#ffffff",
        panel="#f3f5f8",
        line="#c6ccd6",
        ink="#1b1f27",
        mute="#4d5766",
        acc="#c2410c",
        on_acc="#ffffff",
        neg="#1d4ed8",
        flat="#8b95a5",
    ),
}


def fmt(value: float, lang: str, decimals: int = 0, sign: bool = False) -> str:
    """Format a number with the separators of the language (true minus sign, LRM in Hebrew)."""
    t = MARKS[lang]
    s = (
        f"{abs(value):,.{decimals}f}".replace(",", "\0")
        .replace(".", t["decimal"])
        .replace("\0", t["thousands"])
    )
    mark = "\u200e" if t["rtl"] else ""
    if value < 0:
        return mark + "\u2212" + s
    return mark + (("+" + s) if sign and value > 0 else s)


def wrap(s: str, width: int) -> list[str]:
    """Split text into lines of at most ``width`` characters, breaking only between words."""
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def text(x, y, s, fill, size, weight=400, anchor="start", rtl=False, mono=False) -> str:
    """Return an SVG text element; ``anchor`` is visual (``start`` = left edge, also in RTL)."""
    d = ' direction="rtl" unicode-bidi="plaintext"' if rtl else ""
    if rtl and anchor in ("start", "end"):
        anchor = "end" if anchor == "start" else "start"
    fam = MONO if mono else FONT
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}"{d} font-family="{fam}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}">{escape(s)}</text>'
    )


def svg(w: int, h: int, alt: str, body: list[str]) -> str:
    """Wrap drawing elements in an accessible SVG document."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(alt)}"><title>{escape(alt)}</title>{"".join(body)}</svg>\n'
    )


def mark_bars(x: int, y: int, c: dict) -> str:
    """Default mark: a panel with three horizontal bars, the first one in the accent colour."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    for i in range(3):
        ry = y + 26 + i * 38
        fill = c["acc"] if i == 0 else c["flat"]
        g.append(f'<rect x="{x + 26}" y="{ry}" width="98" height="28" rx="7" fill="{fill}"/>')
        g.append(
            f'<rect x="{x + 40}" y="{ry + 11}" width="{54 if i == 0 else 38}" height="6" rx="3" '
            f'fill="{c["on_acc"] if i == 0 else c["bg"]}" opacity="0.85"/>'
        )
    return "".join(g)


def mark_wave(x: int, y: int, c: dict) -> str:
    """Mark for noise and signal: a flat line with one accent spike inside a panel."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    pts = [
        (24, 80),
        (44, 74),
        (58, 86),
        (72, 70),
        (82, 92),
        (94, 60),
        (104, 98),
        (114, 76),
        (126, 82),
    ]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x + px} {y + py}" for i, (px, py) in enumerate(pts))
    g.append(
        f'<path d="{path}" fill="none" stroke="{c["flat"]}" stroke-width="5" stroke-linecap="round" '
        f'stroke-linejoin="round"/>'
    )
    g.append(f'<circle cx="{x + 94}" cy="{y + 60}" r="9" fill="{c["acc"]}"/>')
    g.append(
        f'<line x1="{x + 24}" y1="{y + 118}" x2="{x + 126}" y2="{y + 118}" stroke="{c["line"]}" stroke-width="3"/>'
    )
    return "".join(g)


def mark_gap(x: int, y: int, c: dict) -> str:
    """Mark for an estimate against a measurement: a tall outlined bar beside a short accent bar."""
    g = [
        f'<rect x="{x}" y="{y}" width="150" height="150" rx="26" fill="{c["panel"]}" '
        f'stroke="{c["line"]}" stroke-width="2"/>'
    ]
    g.append(
        f'<rect x="{x + 28}" y="{y + 26}" width="38" height="98" rx="8" fill="none" '
        f'stroke="{c["flat"]}" stroke-width="5" stroke-dasharray="9 7"/>'
    )
    g.append(f'<rect x="{x + 84}" y="{y + 100}" width="38" height="24" rx="8" fill="{c["acc"]}"/>')
    g.append(
        f'<line x1="{x + 24}" y1="{y + 126}" x2="{x + 126}" y2="{y + 126}" stroke="{c["line"]}" stroke-width="3"/>'
    )
    return "".join(g)


MARK_FUNCS = {"bars": mark_bars, "wave": mark_wave, "gap": mark_gap}


def banner(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return the README banner for one language and theme (``{name}`` fields of the tag are filled from ``spec["vars"]``)."""
    c, T = THEMES[theme], spec["text"][lang]
    tag = T["tag"].format(**spec["vars"](facts, lang)) if "vars" in spec else T["tag"]
    rtl = MARKS[lang]["rtl"]
    w, h = 1280, 300
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    mark = MARK_FUNCS[spec.get("mark", "bars")]
    if rtl:
        body.append(mark(w - 70 - 150, 75, c))
        ax = w - 70 - 150 - 36
    else:
        body.append(mark(70, 75, c))
        ax = 70 + 150 + 36
    side = "end" if rtl else "start"
    body.append(text(ax, 110, spec["repo"], c["acc"], 20, 600, side, mono=True))
    body.append(
        text(
            ax,
            168,
            T["title"],
            c["ink"],
            min(56, int(930 / (len(T["title"]) * 0.52))),
            700,
            side,
            rtl,
        )
    )
    for k, line in enumerate(wrap(tag, 78 if not rtl else 66)):
        body.append(text(ax, 212 + k * 30, line, c["ink"], 22, 400, side, rtl))
    body.append(text(ax, 276, T["chips"], c["mute"], 16, 400, side, rtl))
    return svg(w, h, f"{spec['repo']}: {tag}", body)


def cards(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return the four finding cards; ``spec["cards"]`` gives value callables and tones."""
    c, T = THEMES[theme], spec["text"][lang]
    rtl = MARKS[lang]["rtl"]
    shown = [card["value"](facts, lang) for card in spec["cards"]]
    w, h, cw, gap = 1280, 220, 292, 20
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    order = list(range(4))
    if rtl:
        order.reverse()
    for pos, i in enumerate(order):
        x = 30 + pos * (cw + gap)
        body.append(
            f'<rect x="{x}" y="24" width="{cw}" height="172" rx="14" fill="{c["panel"]}" '
            f'stroke="{c["line"]}" stroke-width="1.5"/>'
        )
        cx = x + cw - 24 if rtl else x + 24
        anchor = "end" if rtl else "start"
        fill = c.get(spec["cards"][i].get("tone", "ink"), c["ink"])
        size = 50 if len(shown[i]) <= 8 else 38
        body.append(text(cx, 90, shown[i], fill, size, 700, anchor))
        label = (
            T["cards"][i].format(**spec["vars"](facts, lang)) if "vars" in spec else T["cards"][i]
        )
        for k, line in enumerate(wrap(label, 30 if not rtl else 26)[:4]):
            body.append(text(cx, 124 + k * 21, line, c["ink"], 15, 400, anchor, rtl))
    v = spec["vars"](facts, lang) if "vars" in spec else {}
    alt = "; ".join(f"{n} {lbl.format(**v)}" for n, lbl in zip(shown, T["cards"], strict=True))
    return svg(w, h, alt, body)


def chart(spec: dict, lang: str, theme: str, facts: dict) -> str:
    """Return a horizontal bar chart: one bar per row of ``spec["chart"]["rows"]``, common scale."""
    c, T = THEMES[theme], spec["text"][lang]
    ch = spec["chart"]
    rtl = MARKS[lang]["rtl"]
    rows = [(r["label"][lang], r["value"](facts), r.get("tone", "flat")) for r in ch["rows"]]
    dec = ch.get("decimals", 0)
    w = 1280
    top, rh = 96, 52
    h = top + rh * len(rows) + 70
    vmax = max(abs(v) for _, v, _ in rows)
    lab_w, val_w = 420, 150
    x0 = w - 40 - lab_w if rtl else 40 + lab_w
    span = w - 80 - lab_w - val_w
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="{c["bg"]}"/>']
    body.append(
        text(
            w - 40 if rtl else 40,
            52,
            T["chart_title"],
            c["ink"],
            min(26, int(1160 / (len(T["chart_title"]) * 0.56))),
            700,
            "end" if rtl else "start",
            rtl,
        )
    )
    for i, (label, v, tone) in enumerate(rows):
        y = top + i * rh
        n = max(2, round(span * abs(v) / vmax)) if vmax else 2
        bare = v == 0 and not ch.get("zero_stub", True)  # a zero draws no bar when the spec says so
        n = 0 if bare else n
        fill = c.get(tone, c["flat"])
        if rtl:
            bx = x0 - n
            if not bare:
                body.append(
                    f'<rect x="{bx}" y="{y}" width="{n}" height="30" rx="6" fill="{fill}"/>'
                )
            body.append(text(w - 40, y + 21, label, c["ink"], 18, 500, "end", True))
            body.append(text(bx - 14, y + 22, fmt(v, lang, dec), c["ink"], 19, 700, "end"))
        else:
            if not bare:
                body.append(
                    f'<rect x="{x0}" y="{y}" width="{n}" height="30" rx="6" fill="{fill}"/>'
                )
            body.append(text(40, y + 21, label, c["ink"], 18, 500, "start"))
            body.append(text(x0 + n + 14, y + 22, fmt(v, lang, dec), c["ink"], 19, 700, "start"))
    foot = ch.get("note", {}).get(lang, "")
    if foot:
        body.append(
            text(
                w - 40 if rtl else 40,
                h - 24,
                foot,
                c["mute"],
                15,
                400,
                "end" if rtl else "start",
                rtl,
            )
        )
    alt = f"{T['chart_title']}: " + "; ".join(f"{a} {fmt(v, lang, dec)}" for a, v, _ in rows)
    return svg(w, h, alt, body)


def write_all(spec: dict, out: Path, facts: dict) -> list[str]:
    """Write every SVG and return the file names."""
    names = []
    for lang in LANGS:
        for theme in THEMES:
            drawn = {
                "banner": banner(spec, lang, theme, facts),
                "cards": cards(spec, lang, theme, facts),
                "chart": chart(spec, lang, theme, facts),
            }
            for kind, source in drawn.items():
                name = f"{kind}-{lang}-{theme}.svg"
                (out / name).write_text(source, encoding="utf-8")
                names.append(name)
    return names


# --------------------------------------------------------------------------------------------
# Repository-specific part: where each number comes from, and the five-language texts.
# --------------------------------------------------------------------------------------------

import json  # noqa: E402
import re  # noqa: E402
import zipfile  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PAPER = ROOT / "docs" / "paper" / "paper-final-en.docx"
PARITY = re.compile(
    r"permutation test of parity between the two partitions gives p = ([0-9.]+) for hash:32"
    r".{0,80}?and p = ([0-9.]+) for onnx:384"
)


def paper_parity() -> tuple[float, float]:
    """Read the two parity p-values from the sealed paper (DOCX, standard library only).

    Returns
    -------
    tuple of float
        ``p`` of hash:32 and ``p`` of onnx:384. No script of the repository computes them, so
        the paper is the only source; the DOCX is sealed in the ``paper`` stage of the chain.
    """
    xml = zipfile.ZipFile(PAPER).read("word/document.xml").decode("utf-8")
    runs = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", xml, flags=re.S))
    hit = PARITY.search(re.sub(r"\s+", " ", runs))
    if hit is None:
        raise SystemExit("parity sentence not found in the paper")
    return float(hit.group(1)), float(hit.group(2))


def audited_systems() -> list[str]:
    """List the distinct systems of the audit table of ``docs/audit-receipts.md``."""
    names: list[str] = []
    for line in (ROOT / "docs" / "audit-receipts.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith(("| System", "|---")):
            name = line.split("|")[1].strip()
            if name not in names:
                names.append(name)
    return names


def measure() -> dict:
    """Read every number the pictures and the README show from the sealed data files.

    Returns
    -------
    dict
        Floors (score-term RMS, in days of decay and in importance points) and firing rates of
        the three instruments, the parity p-values, the audit count, the seal and the test count;
        also written to ``facts.json`` and locked by ``tests_readme/test_brand_numbers.py``.
    """
    cal = json.loads((ROOT / "output" / "calibration.json").read_text(encoding="utf-8"))
    v3 = json.loads((ROOT / "analysis" / "v3_disjoint_ci.json").read_text(encoding="utf-8"))
    run = sorted(p.name for p in (ROOT / "runs").iterdir() if (p / "manifest.json").is_file())[-1]
    prov = json.loads((ROOT / "runs" / run / "manifest.json").read_text(encoding="utf-8"))[
        "provenance"
    ]
    p32, ponnx = paper_parity()
    facts: dict = {"instruments": {}, "rates": {}}
    for key, inst in cal["instruments"].items():
        sig = inst["floor_in_signal_units"]
        facts["instruments"][key] = {
            "dim": inst["dim"],
            "floor_rms": inst["floor_score_term_measured_rms"],
            "per_decay": sig["per_one_day_decay"],
            "per_importance": sig["per_one_importance_point"],
            "n_pairs": inst["n_null_pairs"],
        }
        facts["rates"][key] = {
            cut: {k: v3["rates"][key][cut][k] for k in ("k", "n", "rate")}
            for cut in ("consecutivos", "disjuntos", "disjuntos_impar")
        }
    consts = cal["constants"]
    by_file = {
        p.name: len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), flags=re.M))
        for p in sorted((ROOT / "tests").glob("test_*.py"))
    }
    run_all = (ROOT / "run_all.py").read_text(encoding="utf-8")
    run_by_all = re.findall(r'run\("tests/(test_\w+\.py)"\)', run_all)
    e1 = json.loads((ROOT / "output" / "e1_null.json").read_text(encoding="utf-8"))
    pins = json.loads((ROOT / "code" / "onnx_model_pins.json").read_text(encoding="utf-8"))
    pn = json.loads((ROOT / "output" / "paper_numbers.json").read_text(encoding="utf-8"))
    inst = json.loads(
        next(
            (ROOT / "data" / "frozen" / "instance-evidence").glob("noise_floor_declared__*.json")
        ).read_text(encoding="utf-8")
    )
    rankings = pn["e4_trigger"]["rankings"]
    hash32 = next(r for r in inst["records"] if r["embedder"] == "hash" and r["dim"] == 32)
    facts.update(
        {
            "decay": consts["one_day_decay_spread_at_age0"],
            "importance": consts["importance_step"],
            "theta": v3["theta"],
            "n_generations": v3["n_generations"],
            "n_vault": v3["n_vault"],
            "parity_hash32": p32,
            "parity_onnx": ponnx,
            "systems": len(audited_systems()),
            "run_id": run,
            "root": prov["root"],
            "chain_head": prov["chain_head"],
            "stages": len(prov["stages"]),
            "sealed_files": sum(s["nfiles"] for s in prov["stages"]),
            "tests": sum(by_file.values()),
            "tests_by_file": by_file,
            "tests_run_by_run_all": sum(by_file[n] for n in run_by_all),
            "temperature": e1["corpus"]["generator"]["temperature"],
            "engine": e1["corpus"]["generator"]["model"],
            "onnx_model": pins["model_id"],
            "onnx_bytes": pins["model_onnx_bytes"],
            "figures": len(list((ROOT / "output" / "figures").glob("*.png"))),
            "instance": {
                "sigma": hash32["sigma_cos_ruido"],
                "decay": hash32["sinal_espalhamento_decay_dia"],
                "importance": hash32["sinal_ponto_importancia"],
            },
            "cleanroom_sigma_hash32": pn["noise_floor_sigma_by_instrument"]["hash:32"],
            "rank_rho_min": min(r["ranking_spearman_rho"] for r in rankings.values()),
            "rank_rho_max": max(r["ranking_spearman_rho"] for r in rankings.values()),
            "rank_p_min": min(r["ranking_p_perm"] for r in rankings.values()),
        }
    )
    return facts


def _vars(f: dict, lang: str) -> dict:
    """Return the values that fill the ``{name}`` fields of the captions and of the tag."""
    r = f["rates"]["hash:32"]
    return {
        "x": fmt(f["instruments"]["hash:32"]["per_decay"], lang, 3),
        "k1": r["disjuntos"]["k"],
        "n1": r["disjuntos"]["n"],
        "k2": r["disjuntos_impar"]["k"],
        "n2": r["disjuntos_impar"]["n"],
    }


def _row(en, pt, es, it, he):
    """Return one label in the five languages, keyed by language code."""
    return {"en": en, "pt-BR": pt, "es": es, "it": it, "he": he}


SPEC = {
    "repo": "noisy-tv-measurement-channel",
    "mark": "wave",
    "vars": _vars,
    "text": {
        "en": dict(
            title="The noisy TV in the measurement channel",
            tag="Resampling alone moves the retrieval score of a d = 32 hash embedder by {x}\u00d7 one day of recency decay.",
            chips="clean-room harness  \u00b7  pre-registered, then amended in the open  \u00b7  sealed SHA-256 chain",
            cards=[
                "one day of recency decay: the resampling floor of the score term (hash, d=32)",
                "of pairs fire a 0.10 threshold on pure resampling, in the two disjoint partitions ({k1}/{n1}, {k2}/{n2})",
                "of a day of decay spent on resampling alone by a well-dimensioned semantic encoder (ONNX, d = 384)",
                "audited agent-memory systems state their gate in units of their own instrument's floor",
            ],
            chart_title="Floor of the retrieval-score term on pure resampling, in days of recency decay",
            note="Measurand fixed in a dated post-data amendment: exploratory, not pre-registered. Conditional on one vault and one stimulus.",
        ),
        "pt-BR": dict(
            title="A noisy TV no canal de medi\u00e7\u00e3o",
            tag="S\u00f3 a reamostragem j\u00e1 move o score de recupera\u00e7\u00e3o de um embedder de hash (d = 32) em {x}\u00d7 um dia de decaimento de rec\u00eancia.",
            chips="arcabou\u00e7o de sala limpa  \u00b7  pr\u00e9-registrado e emendado \u00e0s claras  \u00b7  cadeia SHA-256 selada",
            cards=[
                "um dia de decaimento de rec\u00eancia: o piso de reamostragem do termo de score (hash, d=32)",
                "dos pares disparam um limiar de 0,10 s\u00f3 por reamostragem, nas duas parti\u00e7\u00f5es disjuntas ({k1}/{n1}, {k2}/{n2})",
                "de um dia de decaimento gastos s\u00f3 em reamostragem por um encoder sem\u00e2ntico bem dimensionado (ONNX, d = 384)",
                "sistemas de mem\u00f3ria de agentes auditados exprimem o gate em unidades do piso do pr\u00f3prio instrumento",
            ],
            chart_title="Piso do termo de score de recupera\u00e7\u00e3o em reamostragem pura, em dias de decaimento de rec\u00eancia",
            note="Mensurando fixado em emenda p\u00f3s-dados datada: explorat\u00f3rio, n\u00e3o pr\u00e9-registrado. Condicional a um cofre e a um est\u00edmulo.",
        ),
        "es": dict(
            title="La noisy TV en el canal de medici\u00f3n",
            tag="Solo el remuestreo ya mueve la puntuaci\u00f3n de recuperaci\u00f3n de un embedder de hash (d = 32) en {x}\u00d7 un d\u00eda de decaimiento de recencia.",
            chips="arn\u00e9s de sala limpia  \u00b7  preinscrito y enmendado a la vista  \u00b7  cadena SHA-256 sellada",
            cards=[
                "un d\u00eda de decaimiento de recencia: piso de remuestreo de la puntuaci\u00f3n (hash, d=32)",
                "de los pares alcanzan o superan un umbral de 0,10 por puro remuestreo (particiones disjuntas: {k1}/{n1}, {k2}/{n2})",
                "de un d\u00eda de decaimiento gastados solo en remuestreo por un encoder sem\u00e1ntico bien dimensionado (ONNX, d = 384)",
                "sistemas de memoria de agentes auditados expresan su gate en unidades del piso de su propio instrumento",
            ],
            chart_title="Piso del t\u00e9rmino de puntuaci\u00f3n de recuperaci\u00f3n en remuestreo puro, en d\u00edas de decaimiento de recencia",
            note="Mensurando fijado en una enmienda posterior a los datos y fechada: exploratorio, no preinscrito. Condicional a un acervo y a un est\u00edmulo.",
        ),
        "it": dict(
            title="La noisy TV nel canale di misura",
            tag="Il solo ricampionamento sposta il punteggio di recupero di un embedder hash (d = 32) di {x}\u00d7 un giorno di decadimento di recenza.",
            chips="banco di prova in sala pulita  \u00b7  preregistrato e emendato alla luce del sole  \u00b7  catena SHA-256 sigillata",
            cards=[
                "un giorno di decadimento di recenza: rumore di fondo da ricampionamento del punteggio (hash, d=32)",
                "delle coppie raggiungono la soglia di 0,10 per solo ricampionamento (partizioni disgiunte: {k1}/{n1}, {k2}/{n2})",
                "di un giorno di decadimento spesi per solo ricampionamento da un encoder semantico ben dimensionato (ONNX, d = 384)",
                "sistemi di memoria verificati esprimono il gate in unit\u00e0 del rumore di fondo del proprio strumento",
            ],
            chart_title="Rumore di fondo del termine di punteggio di recupero con solo ricampionamento, in giorni di decadimento di recenza",
            note="Misurando fissato in un emendamento successivo ai dati, datato: esplorativo, non preregistrato. Condizionato a un archivio e a uno stimolo.",
        ),
        "he": dict(
            title="\u05d4\u05d8\u05dc\u05d5\u05d5\u05d9\u05d6\u05d9\u05d4 \u05d4\u05e8\u05d5\u05e2\u05e9\u05ea \u05d1\u05e2\u05e8\u05d5\u05e5 \u05d4\u05de\u05d3\u05d9\u05d3\u05d4",
            tag="\u05d3\u05d2\u05d9\u05de\u05d4 \u05d7\u05d5\u05d6\u05e8\u05ea \u05d1\u05dc\u05d1\u05d3 \u05de\u05e9\u05e0\u05d4 \u05d0\u05ea \u05e6\u05d9\u05d5\u05df \u05d4\u05d0\u05d7\u05d6\u05d5\u05e8 \u05e9\u05dc \u05de\u05d5\u05d3\u05dc \u05d4\u05d4\u05d8\u05de\u05e2\u05d4 \u05de\u05d1\u05d5\u05e1\u05e1 \u05d2\u05d9\u05d1\u05d5\u05d1 (d=32) \u05e4\u05d9 {x} \u05de\u05d3\u05e2\u05d9\u05db\u05ea \u05d4\u05e2\u05d3\u05db\u05e0\u05d9\u05d5\u05ea \u05e9\u05dc \u05d9\u05d5\u05dd \u05d0\u05d7\u05d3.",
            chips="\u05de\u05e2\u05e8\u05da \u05d1\u05d3\u05d9\u05e7\u05d4 \u05d1\u05e1\u05d1\u05d9\u05d1\u05d4 \u05e0\u05e7\u05d9\u05d9\u05d4  \u00b7  \u05e0\u05e8\u05e9\u05dd \u05de\u05e8\u05d0\u05e9 \u05d5\u05ea\u05d5\u05e7\u05df \u05d1\u05d2\u05dc\u05d5\u05d9  \u00b7  \u05e9\u05e8\u05e9\u05e8\u05ea SHA-256 \u05d7\u05ea\u05d5\u05de\u05d4",
            cards=[
                "\u05d9\u05d5\u05dd \u05d0\u05d7\u05d3 \u05e9\u05dc \u05d3\u05e2\u05d9\u05db\u05ea \u05e2\u05d3\u05db\u05e0\u05d9\u05d5\u05ea: \u05e8\u05e6\u05e4\u05ea \u05d4\u05d3\u05d2\u05d9\u05de\u05d4 \u05d4\u05d7\u05d5\u05d6\u05e8\u05ea \u05e9\u05dc \u05d1\u05d9\u05d8\u05d5\u05d9 \u05d4\u05e6\u05d9\u05d5\u05df \u05d1\u05de\u05d5\u05d3\u05dc \u05d4\u05d4\u05d8\u05de\u05e2\u05d4 \u05de\u05d1\u05d5\u05e1\u05e1 \u05d2\u05d9\u05d1\u05d5\u05d1 (d=32)",
                "\u05de\u05d4\u05d6\u05d5\u05d2\u05d5\u05ea \u05de\u05e4\u05e2\u05d9\u05dc\u05d9\u05dd \u05e1\u05e3 \u05e9\u05dc 0.10 \u05e8\u05e7 \u05de\u05d3\u05d2\u05d9\u05de\u05d4 \u05d7\u05d5\u05d6\u05e8\u05ea, \u05d1\u05e9\u05ea\u05d9 \u05d4\u05d7\u05dc\u05d5\u05e7\u05d5\u05ea \u05dc\u05dc\u05d0 \u05d7\u05e4\u05d9\u05e4\u05d4 ({k1}/{n1}, {k2}/{n2})",
                "\u05de\u05d9\u05d5\u05dd \u05d3\u05e2\u05d9\u05db\u05ea \u05e2\u05d3\u05db\u05e0\u05d9\u05d5\u05ea \u05e0\u05e6\u05e8\u05da \u05d1\u05d3\u05d2\u05d9\u05de\u05d4 \u05d7\u05d5\u05d6\u05e8\u05ea \u05d1\u05dc\u05d1\u05d3 \u05e2\u05dc \u05d9\u05d3\u05d9 \u05de\u05e7\u05d5\u05d3\u05d3 \u05e1\u05de\u05e0\u05d8\u05d9 \u05d1\u05e2\u05dc \u05de\u05e1\u05e4\u05e8 \u05de\u05de\u05d3\u05d9\u05dd \u05de\u05ea\u05d0\u05d9\u05dd (ONNX, d=384)",
                "\u05de\u05e2\u05e8\u05db\u05d5\u05ea \u05d6\u05d9\u05db\u05e8\u05d5\u05df \u05dc\u05e1\u05d5\u05db\u05e0\u05d9\u05dd \u05e9\u05e0\u05d1\u05d3\u05e7\u05d5 \u05de\u05d1\u05d9\u05e2\u05d5\u05ea \u05d0\u05ea \u05d4\u05e1\u05e3 \u05d1\u05d9\u05d7\u05d9\u05d3\u05d5\u05ea \u05e9\u05dc \u05e8\u05e6\u05e4\u05ea \u05d4\u05db\u05dc\u05d9 \u05e9\u05dc\u05d4\u05df",
            ],
            chart_title="\u05e8\u05e6\u05e4\u05ea \u05d1\u05d9\u05d8\u05d5\u05d9 \u05d4\u05e6\u05d9\u05d5\u05df \u05d1\u05d0\u05d7\u05d6\u05d5\u05e8 \u05d1\u05d3\u05d2\u05d9\u05de\u05d4 \u05d7\u05d5\u05d6\u05e8\u05ea \u05d1\u05dc\u05d1\u05d3, \u05d1\u05d9\u05de\u05d9 \u05d3\u05e2\u05d9\u05db\u05ea \u05e2\u05d3\u05db\u05e0\u05d9\u05d5\u05ea",
            note="\u05d4\u05de\u05d3\u05d3 \u05e0\u05e7\u05d1\u05e2 \u05d1\u05ea\u05d9\u05e7\u05d5\u05df \u05de\u05d0\u05d5\u05d7\u05e8 \u05de\u05ea\u05d5\u05d0\u05e8\u05da: \u05d7\u05e7\u05e8\u05e0\u05d9, \u05dc\u05d0 \u05e0\u05e8\u05e9\u05dd \u05de\u05e8\u05d0\u05e9. \u05ea\u05dc\u05d5\u05d9 \u05d1\u05d0\u05d5\u05e1\u05e3 \u05d0\u05d7\u05d3 \u05d5\u05d1\u05d9\u05d7\u05d9\u05d3\u05ea \u05d2\u05d5\u05e8\u05dd \u05d0\u05d7\u05ea.",
        ),
    },
    "cards": [
        {
            "value": lambda f, lang: (
                fmt(f["instruments"]["hash:32"]["per_decay"], lang, 3) + "\u00d7"
            ),
            "tone": "acc",
        },
        {
            "value": lambda f, lang: (
                fmt(f["rates"]["hash:32"]["disjuntos"]["rate"] * 100, lang, 1)
                + "% / "
                + fmt(f["rates"]["hash:32"]["disjuntos_impar"]["rate"] * 100, lang, 1)
                + "%"
            ),
            "tone": "acc",
        },
        {
            "value": lambda f, lang: fmt(f["instruments"]["onnx:384"]["per_decay"], lang, 3),
            "tone": "neg",
        },
        {"value": lambda f, lang: f"0/{f['systems']}", "tone": "ink"},
    ],
    "chart": {
        "decimals": 3,
        "rows": [
            {
                "label": _row(
                    "One day of recency decay (reference)",
                    "Um dia de decaimento de rec\u00eancia (refer\u00eancia)",
                    "Un d\u00eda de decaimiento de recencia (referencia)",
                    "Un giorno di decadimento di recenza (riferimento)",
                    "\u05d9\u05d5\u05dd \u05d0\u05d7\u05d3 \u05e9\u05dc \u05d3\u05e2\u05d9\u05db\u05ea \u05e2\u05d3\u05db\u05e0\u05d9\u05d5\u05ea (\u05d9\u05d9\u05d7\u05d5\u05e1)",
                ),
                "value": lambda f: f["decay"] / f["decay"],
                "tone": "flat",
            },
            {
                "label": _row(
                    "Hash embedder, d = 32 (deployed)",
                    "Embedder de hash, d = 32 (em produ\u00e7\u00e3o)",
                    "Embedder de hash, d = 32 (en producci\u00f3n)",
                    "Embedder hash, d = 32 (in produzione)",
                    "\u05de\u05d5\u05d3\u05dc \u05d4\u05d8\u05de\u05e2\u05d4 \u05de\u05d1\u05d5\u05e1\u05e1 \u05d2\u05d9\u05d1\u05d5\u05d1, d = 32 (\u05d1\u05d9\u05d9\u05e6\u05d5\u05e8)",
                ),
                "value": lambda f: f["instruments"]["hash:32"]["per_decay"],
                "tone": "acc",
            },
            {
                "label": _row(
                    "Hash embedder, d = 384 (control)",
                    "Embedder de hash, d = 384 (controle)",
                    "Embedder de hash, d = 384 (control)",
                    "Embedder hash, d = 384 (controllo)",
                    "\u05de\u05d5\u05d3\u05dc \u05d4\u05d8\u05de\u05e2\u05d4 \u05de\u05d1\u05d5\u05e1\u05e1 \u05d2\u05d9\u05d1\u05d5\u05d1, d = 384 (\u05d1\u05d9\u05e7\u05d5\u05e8\u05ea)",
                ),
                "value": lambda f: f["instruments"]["hash:384"]["per_decay"],
                "tone": "flat",
            },
            {
                "label": _row(
                    "Semantic encoder (ONNX), d = 384",
                    "Encoder sem\u00e2ntico (ONNX), d = 384",
                    "Encoder sem\u00e1ntico (ONNX), d = 384",
                    "Encoder semantico (ONNX), d = 384",
                    "\u05de\u05e7\u05d5\u05d3\u05d3 \u05e1\u05de\u05e0\u05d8\u05d9 (ONNX), d = 384",
                ),
                "value": lambda f: f["instruments"]["onnx:384"]["per_decay"],
                "tone": "neg",
            },
        ],
    },
}
for _lang, _t in SPEC["text"].items():
    SPEC["chart"].setdefault("note", {})[_lang] = _t["note"]


def lab_mark_dark() -> None:
    """Derive ``lab-lockup-dark.png`` from the laboratory's original light file (needs Pillow, a matplotlib dependency)."""
    from PIL import Image

    light = Image.open(OUT / "lab-lockup-light.png").convert("RGBA")
    ink = tuple(int(THEMES["dark"]["ink"][i : i + 2], 16) for i in (1, 3, 5))
    dark = Image.new("RGBA", light.size, (*ink, 0))
    dark.putalpha(light.getchannel("A"))
    dark.save(OUT / "lab-lockup-dark.png", optimize=True)


def main() -> None:
    """Write ``facts.json``, every SVG and the dark laboratory mark next to this file."""
    facts = measure()
    (OUT / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    names = write_all(SPEC, OUT, facts)
    lab_mark_dark()
    print(f"{len(names)} images + facts.json + lab-lockup-dark.png")


if __name__ == "__main__":
    main()
