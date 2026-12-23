# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""The README art and the five README files carry the published numbers, and only those.

Purpose
-------
Locks four things: (1) ``assets/brand/facts.json`` and every picture are what
``assets/brand/make_brand.py`` produces today from the sealed data files; (2) the headline numbers
equal the values the paper prints; (3) each of the five README files prints those numbers, formatted
for its language; (4) the five files are structurally equal (same numbers, link targets, sections,
tables and pictures), so a translation cannot drift from the English text. It also checks that every
file added for the README sits outside the sealed globs, so the seal is unchanged.

Inputs
------
The sealed data files read by ``make_brand.py``, the five README files and ``assets/``.

Outputs
-------
Standard unittest result.

How to run
----------
``python3 -m unittest discover -s tests_readme`` from the repository root (standard library only;
the dark laboratory mark is compared only when Pillow is installed).

Status
------
Presentation checks of results already registered; nothing here is an analysis.

Author
------
Carlos Ulisses Flores, ORCID 0000-0002-6034-7765.
https://github.com/ulissesflores/noisy-tv-measurement-channel
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
import unittest
from collections import Counter
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "assets" / "brand"
LANGS = {
    "en": "README.md",
    "pt-BR": "README.pt-BR.md",
    "es": "README.es.md",
    "it": "README.it.md",
    "he": "README.he.md",
}

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("make_brand", BRAND / "make_brand.py")
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)

NUM = re.compile(r"(?:(?<!\w)[−+-])?\d+(?:[.,]\d+)*")
TARGET = re.compile(r'(?:src|srcset|href)="([^"]+)"|\]\(([^)\s]+)\)')

# The project page exists in five languages; each README links its own.
SITE_LANG = re.compile(r"ulissesflores\.com/(?:en|es|it|he)/")


def _normalize(tok: str) -> str:
    """Return one form for a number: no thousands separator, dot decimal, hyphen as the sign."""
    t = tok.replace("−", "-")
    if re.fullmatch(r"[-+]?\d{1,3}(?:[.,]\d{3})+", t):
        return re.sub(r"[.,]", "", t)
    return t.replace(",", ".")


def _profile(text: str) -> tuple[Counter, Counter, Counter]:
    """Return the numbers, link targets and structure of a README, comparable across languages."""
    text = text.replace("\u200e", "")
    plain = TARGET.sub(" ", text)
    plain = re.sub(r"https?://\S+", " ", plain)
    plain = re.sub(r"`[^`]*`", " ", plain)
    nums = Counter(_normalize(t) for t in NUM.findall(plain))
    targets = Counter(
        SITE_LANG.sub("ulissesflores.com/", a or b)
        for a, b in TARGET.findall(text)
        if not re.fullmatch(r"README(\.[\w-]+)?\.md", a or b)
        and "img.shields.io" not in (a or b)
        and not re.search(r"assets/brand/(banner|cards|chart)-", a or b)
    )
    lines = text.split("\n")
    structure = Counter(
        {
            "sections": sum(ln.startswith("## ") for ln in lines),
            "table rows": sum(ln.startswith("|") for ln in lines),
            "pictures": text.count("<picture>"),
            "code blocks": text.count("```") // 2,
            "callouts": sum(ln.startswith("> [!") for ln in lines),
        }
    )
    return nums, targets, structure


class TestArtFacts(unittest.TestCase):
    """The pictures are generated from the sealed data files, never typed."""

    def test_facts_json_is_what_the_generator_measures_today(self) -> None:
        saved = json.loads((BRAND / "facts.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, json.loads(json.dumps(mb.measure())))

    def test_headline_numbers_match_the_published_ones(self) -> None:
        f = mb.measure()
        h32, hh, onnx = (f["instruments"][k] for k in ("hash:32", "hash:384", "onnx:384"))
        self.assertAlmostEqual(h32["floor_rms"], 0.2507, places=4)
        self.assertAlmostEqual(h32["per_decay"], 2.211, places=3)
        self.assertAlmostEqual(h32["per_importance"], 2.507, places=3)
        self.assertAlmostEqual(onnx["floor_rms"], 0.0653, places=4)
        self.assertAlmostEqual(onnx["per_decay"], 0.576, places=3)
        self.assertAlmostEqual(hh["floor_rms"], 0.0723, places=4)
        self.assertAlmostEqual(hh["per_decay"], 0.638, places=3)
        counts = {
            (inst, cut): (r["k"], r["n"])
            for inst, cuts in f["rates"].items()
            for cut, r in cuts.items()
        }
        self.assertEqual(counts[("hash:32", "disjuntos")], (23, 150))
        self.assertEqual(counts[("hash:32", "disjuntos_impar")], (12, 149))
        self.assertEqual(counts[("hash:32", "consecutivos")], (35, 299))
        self.assertEqual(counts[("onnx:384", "consecutivos")], (17, 299))
        self.assertEqual(counts[("hash:384", "consecutivos")], (0, 299))
        self.assertEqual((f["parity_hash32"], f["parity_onnx"]), (0.028, 0.889))
        self.assertEqual((f["systems"], f["sealed_files"], f["stages"]), (8, 68, 10))
        self.assertEqual((f["n_generations"], f["n_vault"]), (300, 60))
        self.assertEqual((f["tests"], f["tests_run_by_run_all"]), (37, 19))

    def test_every_picture_exists_in_five_languages_and_two_themes(self) -> None:
        for lang in LANGS:
            for theme in ("light", "dark"):
                for kind in ("banner", "cards", "chart"):
                    path = BRAND / f"{kind}-{lang}-{theme}.svg"
                    self.assertTrue(path.is_file(), path.name)
                    self.assertIn("<title>", path.read_text(encoding="utf-8"))

    def test_pictures_are_what_the_generator_would_write(self) -> None:
        f = mb.measure()
        for lang in LANGS:
            for theme in ("light", "dark"):
                for kind, draw in (("banner", mb.banner), ("cards", mb.cards), ("chart", mb.chart)):
                    self.assertEqual(
                        (BRAND / f"{kind}-{lang}-{theme}.svg").read_text(encoding="utf-8"),
                        draw(mb.SPEC, lang, theme, f),
                        f"{kind} {lang} {theme}",
                    )

    def test_card_captions_fit_in_three_lines(self) -> None:
        """A longer caption would be cut silently by the engine."""
        f = mb.measure()
        for lang, text in mb.SPEC["text"].items():
            variables = mb.SPEC["vars"](f, lang)
            width = 26 if mb.MARKS[lang]["rtl"] else 30
            for caption in text["cards"]:
                self.assertLessEqual(len(mb.wrap(caption.format(**variables), width)), 3, caption)

    def test_dark_laboratory_mark_is_the_light_one_in_the_dark_ink(self) -> None:
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        light = Image.open(BRAND / "lab-lockup-light.png").convert("RGBA")
        dark = Image.open(BRAND / "lab-lockup-dark.png").convert("RGBA")
        self.assertEqual(light.size, dark.size)
        ink = tuple(int(mb.THEMES["dark"]["ink"][i : i + 2], 16) for i in (1, 3, 5))
        self.assertEqual(light.getchannel("A").tobytes(), dark.getchannel("A").tobytes())
        raw = dark.tobytes()
        seen = {tuple(raw[i : i + 3]) for i in range(0, len(raw), 4) if raw[i + 3] > 0}
        self.assertEqual(seen, {ink})


class TestReadmes(unittest.TestCase):
    """The five README files print the same published numbers."""

    def test_the_finding_carries_three_measured_numbers(self) -> None:
        """The Finding prints the two floors and the size of the audit, and leaves the rest to the table."""
        f = mb.measure()
        for lang, name in LANGS.items():
            text = (ROOT / name).read_text(encoding="utf-8").replace("\u200e", "")
            finding = re.search(r"> \[!IMPORTANT\]\n((?:> .*\n)+)", text)[1]
            bold = re.findall(r"\*\*([\d.,]+)\*\*", finding)
            floors = [
                mb.fmt(f["instruments"][k]["per_decay"], lang, 3).replace("\u200e", "")
                for k in ("hash:32", "onnx:384")
            ]
            self.assertEqual(bold, [*floors, str(f["systems"])], name)

    def test_headlines_in_each_language(self) -> None:
        f = mb.measure()
        h32, onnx = f["instruments"]["hash:32"], f["instruments"]["onnx:384"]
        rates = f["rates"]["hash:32"]
        for lang, name in LANGS.items():
            text = (ROOT / name).read_text(encoding="utf-8")
            expected = [
                mb.fmt(h32["floor_rms"], lang, 4),
                mb.fmt(h32["per_decay"], lang, 3),
                mb.fmt(h32["per_importance"], lang, 3),
                mb.fmt(onnx["per_decay"], lang, 3),
                mb.fmt(rates["disjuntos"]["rate"] * 100, lang, 1) + "%",
                mb.fmt(rates["disjuntos_impar"]["rate"] * 100, lang, 1) + "%",
                mb.fmt(rates["consecutivos"]["rate"] * 100, lang, 1) + "%",
                mb.fmt(f["rates"]["onnx:384"]["consecutivos"]["rate"] * 100, lang, 1) + "%",
                mb.fmt(f["parity_hash32"], lang, 3),
                mb.fmt(f["parity_onnx"], lang, 3),
                "23/150",
                "12/149",
                "35/299",
                "17/299",
                "0/299",
            ]
            for token in expected:
                self.assertTrue(token in text, f"{name} lacks {token}")

    def test_every_cell_of_the_results_table_and_its_two_readings(self) -> None:
        """Every cell of the results table, the isotropy factors and the coverage reading."""
        f = mb.measure()
        cal = json.loads((ROOT / "output" / "calibration.json").read_text(encoding="utf-8"))
        inst = cal["instruments"]
        theta = 0.10
        for lang, name in LANGS.items():
            text = (ROOT / name).read_text(encoding="utf-8")
            expected = []
            for key in ("hash:32", "hash:384", "onnx:384"):
                row = f["instruments"][key]
                expected += [
                    mb.fmt(row["floor_rms"], lang, 4),
                    mb.fmt(row["per_decay"], lang, 3),
                    mb.fmt(row["per_importance"], lang, 3),
                ]
                expected.append(
                    mb.fmt(inst[key]["anisotropy_factor"], lang, 3 if key != "onnx:384" else 2)
                )
            cov = inst["hash:32"]["floor_coverage_topk_rms"]
            expected += [
                mb.fmt(cov, lang, 4),
                mb.fmt(theta / cov, lang, 3),
                mb.fmt(theta / inst["hash:32"]["floor_score_term_measured_rms"], lang, 3),
                "0%",
                f"{f['rates']['hash:384']['consecutivos']['k']}/299",
            ]
            for token in expected:
                self.assertTrue(token in text, f"{name} lacks {token}")

    def test_each_cell_sits_in_its_own_row(self) -> None:
        """Read the results table cell by cell, so a changed number fails where it stands."""
        f = mb.measure()
        rows = ("hash:32", "onnx:384", "hash:384")
        for lang, name in LANGS.items():
            text = (ROOT / name).read_text(encoding="utf-8").replace("\u200e", "")
            table = re.search(r"\n\|[^\n]*θ[^\n]*\|\n\|[-:| ]+\|\n((?:\|[^\n]*\|\n){3})", text)[1]
            for key, line in zip(rows, table.splitlines(), strict=True):
                cells = [c.strip() for c in line.strip("|").split("|")]
                row = f["instruments"][key]
                values = [
                    mb.fmt(row["floor_rms"], lang, 4),
                    mb.fmt(row["per_decay"], lang, 3),
                    mb.fmt(row["per_importance"], lang, 3),
                ]
                self.assertEqual(cells[1:4], [v.replace("\u200e", "") for v in values], name)
                rates = f["rates"][key]
                cuts = ("disjuntos", "disjuntos_impar") if key == "hash:32" else ()
                used = [rates[c] for c in (*cuts, "consecutivos")]
                fired = [f"{r['k']}/{r['n']}" for r in used]
                percent = [mb.fmt(r["rate"] * 100, lang, 1).replace("\u200e", "") for r in used]
                if key == "hash:384":
                    percent = ["0"]
                self.assertEqual(re.findall(r"\d+/\d+", cells[4]), fired, name)
                self.assertEqual(re.findall(r"([\d.,]+)%", cells[4]), percent, name)
                parity = {"hash:32": f["parity_hash32"], "onnx:384": f["parity_onnx"]}.get(key)
                shown = [] if parity is None else [mb.fmt(parity, lang, 3).replace("\u200e", "")]
                self.assertEqual(re.findall(r"\*p\* = ([\d.,]+\d)", cells[4]), shown, name)
                self.assertEqual("ONNX" in cells[0], key == "onnx:384", name)
                self.assertIn(f"*d* = {row['dim']}", cells[0], name)
            theta = mb.fmt(0.1, lang, 2).replace("\u200e", "")
            self.assertRegex(text, r"\|[^|\n]*θ = " + re.escape(theta) + r"[^|\n]*\|\n\|[-:]", name)

    def test_seal_tests_and_instance_numbers(self) -> None:
        f = mb.measure()
        for name in LANGS.values():
            text = (ROOT / name).read_text(encoding="utf-8")
            for token in (
                f"-{f['tests']}_passing-",
                f["run_id"],
                f["root"][:16],
                f["chain_head"][:16],
                f"{f['sealed_files']}",
                f"{f['tests_run_by_run_all']}",
            ):
                self.assertTrue(token in text, f"{name} lacks {token}")

    def test_run_all_still_runs_what_the_readme_says(self) -> None:
        """The README says ``run_all.py`` runs 19 of the 37 tests: read the list from the script."""
        f = mb.measure()
        script = (ROOT / "run_all.py").read_text(encoding="utf-8")
        listed = re.findall(r'run\("tests/(test_\w+\.py)"\)', script)
        self.assertEqual(sorted(listed), ["test_harness.py", "test_paper_numbers.py"])
        self.assertEqual(sum(f["tests_by_file"][n] for n in listed), f["tests_run_by_run_all"])

    def test_language_selector_and_bold_current(self) -> None:
        for lang, name in LANGS.items():
            head = (ROOT / name).read_text(encoding="utf-8").split("</div>")[0]
            for other, target in LANGS.items():
                if other == lang:
                    self.assertNotIn(f"]({target})", head, name)
                else:
                    self.assertIn(f"]({target})", head, name)

    def test_parity_with_english(self) -> None:
        n_en, t_en, s_en = _profile((ROOT / LANGS["en"]).read_text(encoding="utf-8"))
        for lang, name in LANGS.items():
            if lang == "en":
                continue
            n, t, s = _profile((ROOT / name).read_text(encoding="utf-8"))
            self.assertEqual(dict(n_en - n), {}, f"{name}: numbers missing")
            self.assertEqual(dict(n - n_en), {}, f"{name}: numbers added")
            self.assertEqual(dict(t_en - t), {}, f"{name}: link targets missing")
            self.assertEqual(dict(t - t_en), {}, f"{name}: link targets added")
            self.assertEqual(dict(s_en), dict(s), f"{name}: structure differs")

    def test_every_local_file_named_exists(self) -> None:
        """Every local image, link or recording a README names exists in the tree."""
        for name in LANGS.values():
            text = (ROOT / name).read_text(encoding="utf-8")
            for a, b in TARGET.findall(text):
                target = (a or b).split("#")[0]
                if not target or re.match(r"[a-z]+:", target):
                    continue
                self.assertTrue((ROOT / target).exists(), f"{name} names missing {target}")

    def test_no_personal_path_in_a_readme(self) -> None:
        for name in LANGS.values():
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("/Users/", text, name)
            self.assertNotIn("/home/", text, name)


class TestSealUntouched(unittest.TestCase):
    """Everything added for the README sits outside the sealed globs of ``configs/stages.json``."""

    def test_new_files_are_outside_every_sealed_glob(self) -> None:
        stages = json.loads((ROOT / "configs" / "stages.json").read_text(encoding="utf-8"))
        globs = [g for st in stages["stages"] for g in st.get("globs", [])]
        added = [
            *LANGS.values(),
            "NOTICE",
            "tests_readme/test_brand_numbers.py",
            "assets/brand/make_brand.py",
            "assets/brand/facts.json",
            "assets/brand/lab-lockup-light.png",
            "assets/brand/lab-lockup-dark.png",
            *(
                f"assets/brand/{k}-{lg}-{th}.svg"
                for k in ("banner", "cards", "chart")
                for lg in LANGS
                for th in ("light", "dark")
            ),
            *(
                p.relative_to(ROOT).as_posix()
                for p in sorted((ROOT / "assets" / "demo").glob("*"))
                if p.is_file()
            ),
            *(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "docs" / "adr").glob("*.md"))),
        ]
        for rel in added:
            self.assertTrue((ROOT / rel).exists(), rel)
            for pattern in globs:
                self.assertFalse(fnmatch(rel, pattern), f"{rel} would be sealed by {pattern}")


if __name__ == "__main__":
    unittest.main()
