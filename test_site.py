"""Run with 'python -B -m unittest' at the repository root. No network required."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from build import REPO, ROOT, SITE, build, render_pages, sources
from components import safe_url
from evidence.boards import read_tracks
from evidence.placetube import paired_results, read_trials
from evidence.placetube_clearance import analyze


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
        files = [ROOT / "index.html", *(ROOT / "p").glob("*/index.html")]
        names = {name for p in catalog["projects"] for name in (p["id"], *p.get("aliases", []))}
        self.assertEqual({path.parent.name for path in files[1:]}, names)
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

    def test_unknown_visibility_or_missing_asset_leaves_site_untouched(self):
        for field, value, reason in [
            ("scope", "privte", "Unknown source visibility"),
            ("url", "assets/no-such-plot.pdf", "Missing project file"),
        ]:
            catalog = json.loads((ROOT / "catalog.json").read_bytes())
            target_project = catalog["projects"][-1]
            target_project["links"][0][field] = value
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                with self.assertRaisesRegex(ValueError, reason):
                    build(catalog, Path(directory))
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_project_links_keep_access_labels(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        for project in catalog["projects"]:
            public, _, restricted = sources(project).partition("<details>")
            for item in project["links"]:
                target = restricted if item["scope"] == "private" else public
                self.assertIn(item["label"], target, project["id"])

    def test_media_links_resolve_inside_site(self):
        self.assertEqual(safe_url("assets/mark.svg", "../../"), "../../assets/mark.svg")
        self.assertEqual(safe_url("#projects"), "#projects")
        for ref in ("../README.md", "assets/%2E%2E/README.md", "/index.html", "//example.org/file"):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                safe_url(ref)

    def test_invalid_clips_are_detected_before_writing(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        projects = {p["id"]: p for p in catalog["projects"]}
        gait = projects["t800"]["video"]
        tube = projects["placetube"]["video"]
        for source, patch_values, message in [
            (gait, {"runs": gait["runs"][:-1]}, "one-to-one"),
            (gait, {"runs": gait["runs"] + [gait["runs"][0]]}, "one-to-one"),
            (gait, {"src": gait["runs"][1][2]}, "Initial video"),
            (tube, {"chapters": list(reversed(tube["chapters"]))}, "chapter order"),
            (tube, {"speed": 0}, "playback speed"),
        ]:
            with self.subTest(message=message), patch.dict(source, patch_values):
                with tempfile.TemporaryDirectory() as directory:
                    with self.assertRaisesRegex(ValueError, message):
                        build(catalog, Path(directory))
                    self.assertEqual(list(Path(directory).iterdir()), [])

    def test_finished_placements_match_the_release_geometry(self):
        trials = read_trials()
        geometry = analyze(trials)
        self.assertEqual(len(geometry), 38)
        outside = {key for key, g in geometry.items() if g["clearance_mm"] < 0}
        self.assertEqual(len(outside), 22)
        self.assertIn("062", outside)
        self.assertNotIn("071", outside)
        self.assertEqual(sum(trials["holdout", key, "C"]["strict_entry"] for key in outside), 21)
        self.assertTrue(all(v["open_window_strict_steps"] == 8 * int(v["strict_end"])
                            for v in geometry.values()))
        trials["holdout", "071", "C"]["strict_end"] = False
        with self.assertRaisesRegex(ValueError, "Strict endpoint"):
            analyze(trials)

    def test_profile_is_an_entry_point_to_the_same_projects(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        pages = render_pages(catalog)
        profile = pages["README.md"]
        self.assertIn("assets/placetube-071.gif", profile)
        self.assertLess(len(profile.splitlines()), 20)
        for link in re.findall(r"\]\(([^()\n]+)\)", profile):
            if link.startswith(SITE):
                url = urlsplit(link.removeprefix(SITE))
                filename = url.path + "index.html"
                self.assertIn(filename, pages, link)
                if url.fragment:
                    self.assertIn(f'id="{url.fragment}"', pages[filename], link)
            elif link.startswith(REPO + "/tree/main/"):
                self.assertTrue((ROOT / link.removeprefix(REPO + "/tree/main/")).is_dir())
            else:
                self.assertTrue((ROOT / link).is_file(), link)

    def test_experiment_counts_stay_on_the_detail_page(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        trials = read_trials()
        geometry = analyze(trials)
        trials["holdout", "071", "C"].update(placed=False, strict_end=False)
        geometry.pop("071")
        with (tempfile.TemporaryDirectory() as directory,
              patch("build.read_trials", return_value=trials) as read,
              patch("build.check_clearance", return_value=geometry) as verify):
            target = Path(directory)
            build(catalog, target)
            read.assert_called_once()
            verify.assert_called_once_with(trials)
            detail = (target / "p/placetube/index.html").read_text(encoding="utf-8")
            profile = (target / "README.md").read_text(encoding="utf-8")
            for count in ("37/50", "15/50"):
                self.assertIn(count, detail)
                self.assertNotIn(count, profile)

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
