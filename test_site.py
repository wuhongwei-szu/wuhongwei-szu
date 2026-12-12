"""Run with 'python -B -m unittest' at the repository root. No network required."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from build import ROOT, build
from evidence.boards import read_tracks
from evidence.placetube import paired_results, read_trials


class References(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.targets = []
        self.ids = set()
        self.feed(source.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "poster", "src"} and value:
                self.targets.append(value)
            if key == "id":
                if value in self.ids:
                    raise ValueError(f"Duplicate ID: {value}")
                self.ids.add(value)


class PortfolioTests(unittest.TestCase):
    def test_generated_pages_and_navigation(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        build(catalog, ROOT, check=True)
        files = [ROOT / f for f in ("index.html", "resume.html", "resume-en.html")]
        files.extend(ROOT / "p" / p["id"] / "index.html" for p in catalog["projects"])
        pages = {path: References(path) for path in files}
        for source, doc in pages.items():
            for ref in doc.targets:
                url = urlsplit(ref)
                if url.scheme or url.netloc:
                    continue
                path = (source.parent / unquote(url.path)).resolve() if url.path else source
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), (source, ref))
                if url.fragment:
                    self.assertIn(unquote(url.fragment), pages[path].ids, (source, ref))
        for p in catalog["projects"]:
            for view in p.get("views", []):
                self.assertTrue((ROOT / view["src"]).is_file())
            for _, _, video in p.get("video", {}).get("runs", []):
                self.assertTrue((ROOT / video).is_file())

    def test_rebuilding_leaves_unchanged_outputs_alone(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            build(catalog, target)
            outputs = list(target.rglob("*.html")) + [target / "README.md"]
            timestamps = {p: p.stat().st_mtime_ns for p in outputs}
            build(catalog, target)
            self.assertEqual({p: p.stat().st_mtime_ns for p in outputs}, timestamps)
            example = target / "p" / "lca" / "index.html"
            example.write_text("stale", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "p/lca/index.html"):
                build(catalog, target, check=True)
            self.assertEqual(example.read_text(), "stale")
            build(catalog, target)
            build(catalog, target, check=True)

    def test_unknown_group_is_rejected_before_publishing(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        catalog["projects"][-1]["group"] = "typo"
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "typo"):
                build(catalog, Path(directory))
            self.assertFalse(list(Path(directory).iterdir()))

    def test_profile_and_explorer_use_one_snapshot(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        trials = read_trials()
        trials["holdout", "071", "C"].update(placed=False, strict_end=False)
        with tempfile.TemporaryDirectory() as directory, patch("build.read_trials", return_value=trials) as read:
            target = Path(directory)
            build(catalog, target)
            read.assert_called_once()
            for path in ("README.md", "p/placetube/index.html"):
                text = (target / path).read_text(encoding="utf-8")
                self.assertIn("37/50", text)
                self.assertIn("15/50", text)

    def test_placement_cohorts_and_denominators(self):
        trials = read_trials()
        counts, probability = paired_results(trials)
        self.assertEqual(dict(counts), {(True, True): 34, (False, True): 11,
                                       (True, False): 3, (False, False): 2})
        self.assertAlmostEqual(probability, 0.057373046875)
        rows = [t for (group, _, _), t in trials.items() if group == "holdout"]
        self.assertEqual(len(rows), 50)
        self.assertEqual([sum(t[k] for t in rows) for k in ("steps", "placed", "strict_entry", "strict_end")],
                         [83743, 38, 37, 16])

    def test_board_detection_is_stricter_than_localization(self):
        tracks = read_tracks()
        counts = {key: (len(values) - values.count(0), values.count(2)) for key, values in tracks.items()}
        self.assertEqual(counts, {"table": (421, 60), "image-right": (265, 20), "image-left": (144, 0)})
        pair = zip(tracks["table"], tracks["image-right"])
        self.assertEqual([i for i, frame in enumerate(pair) if frame == (2, 2)], [16, 219, 235])

    def test_gait_has_one_sample_per_video_frame(self):
        runs = json.loads((ROOT / "assets/t800.json").read_bytes())
        for name, length, support in (("straight", 500, 448), ("ccw", 1000, 871), ("cw", 1000, 883)):
            series = runs[name]
            self.assertEqual(series["hz"], 50)
            for key in ("measured", "command", "left", "right"):
                self.assertEqual(len(series[key]), length)
            self.assertEqual(sum(a != b for a, b in zip(series["left"], series["right"])), support)
