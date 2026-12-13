"""Run with 'python -B -m unittest' at the repository root. No network required."""

import json
import math
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from build import REPO, ROOT, SITE, build, render_pages, sources
from components import chapter_bar, check_routes, cover_panel, safe_url, video_panel
from evidence.boards import read_tracks
from evidence.depth_tiles import DEFAULT as TILES, read_tiles, totals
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

    def test_public_catalog_does_not_offer_restricted_links(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        for project in catalog["projects"]:
            markup = sources(project)
            for link in project["links"]:
                self.assertEqual(link["scope"], "public")
                self.assertIn(link["label"], markup)
        with self.assertRaisesRegex(ValueError, "restricted link"):
            sources({"id": "example", "links": [{"scope": "private"}]})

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
        self.assertIn(f"[PlaceTube]({SITE}p/placetube/)", profile)
        self.assertIn(f"]({SITE}p/placetube/#replay)", profile)
        for link in re.findall(r"\]\(([^()\n]+)\)", profile):
            if link.startswith(SITE):
                url = urlsplit(link.removeprefix(SITE))
                filename = url.path + "index.html"
                self.assertIn(filename, pages, link)
                if url.fragment:
                    self.assertIn(f'id="{url.fragment}"', pages[filename], link)
            elif link == "https://www.agensi.io/skills/orby-chat-memory-and-reminder-checks":
                self.assertIn(link, pages["p/orby/index.html"])
            elif link.startswith(REPO + "/tree/main/"):
                self.assertTrue((ROOT / link.removeprefix(REPO + "/tree/main/")).is_dir())
            else:
                self.assertTrue((ROOT / link).is_file(), link)

    def test_orby_skill_discovery_and_replay(self):
        data = json.loads((ROOT / "catalog.json").read_bytes())
        pages = render_pages(data)
        product = "https://www.agensi.io/skills/orby-chat-memory-and-reminder-checks"
        author = "https://www.agensi.io/creators/hongwei-wu"
        demo = ROOT / "orby-checks/index.html"
        links = References(demo).targets
        self.assertIn(product, pages["README.md"])
        for link in (product, author):
            self.assertIn(link, pages["p/orby/index.html"])
            self.assertIn(link, links)
        for filename in ("walkthrough.mp4", "walkthrough.zh.vtt"):
            self.assertIn(filename, links)
            self.assertTrue((demo.parent / filename).is_file())

    def test_tool_install_links_precede_the_implementation_notes(self):
        catalog = json.loads((ROOT / "catalog.json").read_bytes())
        pages = render_pages(catalog)
        for item in catalog["projects"]:
            if item["group"] == "tools":
                page = pages["p/" + item["id"] + "/index.html"]
                label = item["links"][0]["label"]
                self.assertEqual(page.count(label), 1)
                self.assertLess(page.index(label), page.index(item["body"][0]["heading"]))
        self.assertIn("git status -sb", pages["p/big-fish/index.html"])
        self.assertIn('src="../../assets/balance-widget.png"', pages["p/balance/index.html"])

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
            self.assertIn("37 次松手后", detail)
            self.assertIn("其中 15 次", detail)
            for count in ("37/50", "15/50"):
                self.assertIn(count, detail)
                self.assertNotIn(count, profile)

    def test_square_routes_are_paired_and_visits_land_inside_their_goals(self):
        data = json.loads((ROOT / "assets/routes.json").read_bytes())
        self.assertEqual(list(check_routes(data)), list(range(3001, 3011)))
        with patch.dict(data, runs=data["runs"][:-1] + [data["runs"][0]]):
            with self.assertRaisesRegex(ValueError, "paired T800"):
                check_routes(data)
        run = next(r for r in data["runs"] if r["status"] == "finished")
        with patch.dict(run, trace=run["trace"][:-1]):
            with self.assertRaisesRegex(ValueError, "steps and visits"):
                check_routes(data)
        with patch.dict(run, trace=run["trace"][:-1] + [[run["steps"], 3000, 0]]):
            with self.assertRaisesRegex(ValueError, "waypoint visits"):
                check_routes(data)

    def test_new_turn_comparison_has_all_four_conditions_and_no_reset_frame(self):
        routes = json.loads((ROOT / "assets/preview-routes.json").read_bytes())
        self.assertEqual(list(check_routes(routes, preview=True)), list(range(4001, 4021)))
        with patch.dict(routes, runs=routes["runs"][:-1] + [routes["runs"][0]]):
            with self.assertRaisesRegex(ValueError, "paired T800"):
                check_routes(routes, preview=True)
        resets = [r for r in routes["runs"] if r["seed"] == 4018]
        self.assertEqual(len(resets), 4)
        for run in resets:
            self.assertEqual((run["status"], run["steps"], run["trace"]), ("terminated", 0, [[0, 0, 0]]))
        with patch.dict(resets[0], status="timeout"):
            with self.assertRaisesRegex(ValueError, "steps and visits"):
                check_routes(routes, preview=True)
        with patch.dict(resets[0], direction="unplanned"):
            with self.assertRaisesRegex(ValueError, "paired T800"):
                check_routes(routes, preview=True)

    def test_orby_uses_only_the_synthetic_states_and_retains_withdrawal(self):
        rows = json.loads((ROOT / "evidence/orby-demo.json").read_bytes())
        self.assertEqual([r["a"] for r in rows], ["红茶", "红茶", "桂花茶", "桂花茶", None, "茉莉茶"])
        self.assertEqual([r["b"] for r in rows], [None] + ["柠檬水"] * 5)
        from components import orby_panel
        self.assertIn("第 2 天 · A · 迟到", orby_panel())
        rows[0]["unplanned"] = True
        with patch("components.json.loads", return_value=rows):
            with self.assertRaisesRegex(ValueError, "synthetic conversation"):
                orby_panel()

    def test_cover_variants_follow_the_measured_solids(self):
        records = json.loads((ROOT / "evidence/cover_fit.json").read_bytes())
        self.assertEqual(cover_panel().count("data-lid="), 3)
        for name, field in (("june", "removed_mm3"), ("translated_june", "low_edge_delta_mm"),
                            ("august", "overlap_mm3")):
            with self.subTest(name=name), patch.dict(records[name], {field: 99}):
                with patch("components.json.loads", return_value=records):
                    with self.assertRaisesRegex(ValueError, "CAD measurement"):
                        cover_panel()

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

    def test_rack_depth_counts_are_nested_for_each_view_and_tile(self):
        views = read_tiles()
        self.assertEqual([totals(tiles) for tiles in views["base"].values()],
                         [(3763, 609), (3253, 450), (2777, 319)])
        self.assertEqual([totals(tiles) for tiles in views["side"].values()],
                         [(3661, 904), (3197, 766), (2761, 661)])
        lines = TILES.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "invalid.csv"
            for fake, message in (([*lines, lines[1]], "repeated"), (lines[:-1], "totals"),
                                  ([lines[0], "base,0,0,16,0,12,1,8,0"], "Non-nested")):
                with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                    file.write_text("\n".join(fake), encoding="utf-8")
                    read_tiles(file)

    def test_board_detection_is_stricter_than_localization(self):
        tracks = read_tracks()
        counts = {key: (len(values) - values.count(0), values.count(2)) for key, values in tracks.items()}
        self.assertEqual(counts, {"table": (421, 60), "image-right": (265, 20), "image-left": (144, 0)})
        pair = zip(tracks["table"], tracks["image-right"])
        self.assertEqual([i for i, frame in enumerate(pair) if frame == (2, 2)], [16, 219, 235])

    def test_keyframes_are_local_to_their_clip(self):
        data = json.loads((ROOT / "catalog.json").read_bytes())
        videos = {p["id"]: p["video"] for p in data["projects"] if "video" in p}
        self.assertEqual(set(videos), {"piper", "placetube", "g1", "celebration", "punch", "t800"})
        for pid, video in videos.items():
            rendered = video_panel(video)
            if pid == "t800":
                for key, frames in (("straight", 500), ("ccw", 1000), ("cw", 1000)):
                    self.assertIn(f'data-run="{key}"', rendered)
                    for _, frame in video["stops"][key]:
                        self.assertLess(frame, frames)
                        self.assertIn(f'data-time="{(frame + 0.25) / 50:.6f}"', rendered)
            else:
                self.assertEqual(rendered.count("data-time="), len(video["chapters"]))
                for label, index in video["chapters"]:
                    self.assertIn(label, rendered)
                    marker = "step" if "speed" in video else "frame"
                    self.assertIn(f'data-{marker}="{index}"', rendered)
                    seconds = (index / video["speed"] if "speed" in video else index + 0.25) / video["fps"]
                    self.assertIn(f'data-time="{seconds:.6f}"', rendered)
        for bad in ([], [["past end", 500]], [["early", -1]], [["fraction", 20.5]], [["a", 0], ["b", 0]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                chapter_bar(bad, 50, 500)
        gait = videos["t800"]
        with patch.dict(gait, stops={"straight": [["a", 10]]}), self.assertRaisesRegex(ValueError, "key frames"):
            video_panel(gait)

    def test_gait_has_one_sample_per_video_frame(self):
        runs = json.loads((ROOT / "assets/t800.json").read_bytes())
        for name, length, support in (("straight", 500, 448), ("ccw", 1000, 871), ("cw", 1000, 883)):
            series = runs[name]
            self.assertEqual(series["hz"], 50)
            for key in ("measured", "command", "left", "right", "horizontal", "lateral", "left_speed", "right_speed"):
                self.assertEqual(len(series[key]), length)
            self.assertEqual(sum(a != b for a, b in zip(series["left"], series["right"])), support)
            for side in ("left", "right"):
                for value, contact in zip(series[side + "_speed"], series[side]):
                    self.assertEqual(value is not None, bool(contact))
            for along, across, planar in zip(series["measured"], series["lateral"], series["horizontal"]):
                self.assertAlmostEqual(math.hypot(along, across), planar, delta=.00013)
        self.assertEqual(runs["cw"]["measured"][652], 0.0276)
        self.assertEqual(runs["cw"]["horizontal"][652], 0.5826)
        self.assertEqual(runs["ccw"]["left_speed"][856], 0.6846)
