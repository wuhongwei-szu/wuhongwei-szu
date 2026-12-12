"""Optional CAD tests. Run python -m unittest evidence.test_cover_fit with Gmsh 4.15.2."""
import tempfile
import unittest
from pathlib import Path

from evidence.cover_fit import compare, evaluate, read_solids, span

try:
    import gmsh
except ImportError:
    gmsh = None


@unittest.skipIf(gmsh is None, "Optional STEP tests require Gmsh")
class CoverTests(unittest.TestCase):
    def setUp(self):
        gmsh.initialize(readConfigFiles=False)
        self.addCleanup(gmsh.finalize)
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
        gmsh.model.add("synthetic")
        self.occ = gmsh.model.occ

    def box(self, *args):
        return [(3, self.occ.addBox(*args))]

    def test_truncated_lid_and_complete_lid(self):
        # Decouple a 4 x 6 x 1 mm collision from a 13 mm edge mismatch.
        body = self.box(0, 0, 0, 40, 72, 3)
        channel = self.box(-1, 60, 1, 12, 10, 3)
        base, _ = self.occ.cut(body, channel)
        june, _ = self.occ.fuse(self.box(0, 0, 3, 40, 59, 2), self.box(0, 49, 2, 4, 6, 1))
        august = self.box(0, 0, 3, 40, 72, 2) + self.box(0, 62, 2, 4, 6, 1)
        self.occ.synchronize()
        saved = span(self.occ, june)
        data = evaluate(self.occ, base, june, august)
        self.assertEqual(span(self.occ, june), saved)
        self.assertEqual(data["shift_y_mm"], 13)
        self.assertEqual(data["june"]["overlap_mm3"], 24)
        self.assertEqual(data["june"]["high_edge_delta_mm"], -13)
        self.assertEqual(data["translated_june"]["overlap_mm3"], 0)
        self.assertEqual(data["translated_june"]["low_edge_delta_mm"], 13)
        self.assertEqual(data["august"]["overlap_mm3"], 0)
        self.assertEqual(data["august"]["solids"], 2)
        self.assertEqual(data["august"]["low_edge_delta_mm"], 0)
        self.assertEqual(data["august"]["high_edge_delta_mm"], 0)

    def test_touching_faces_have_no_volume(self):
        a = self.box(0, 0, 0, 2, 2, 2)
        b = self.box(0, 0, 2, 2, 2, 2)
        self.assertEqual(compare(self.occ, a, b)["overlap_mm3"], 0)

    def test_read_back_local_solid_and_reject_surface(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "part.step"
            with self.assertRaises(ValueError):
                read_solids(self.occ, path)
            self.box(0, 0, 0, 2, 2, 2)
            self.occ.synchronize()
            gmsh.write(str(path))
            parts = read_solids(self.occ, path)
            self.assertEqual(len(parts), 1)
            self.assertAlmostEqual(self.occ.getMass(*parts[0]), 8)
            gmsh.model.add("sheet")
            self.occ.addRectangle(0, 0, 0, 3, 4)
            self.occ.synchronize()
            gmsh.write(str(path))
            with self.assertRaisesRegex(ValueError, "Expected solids"):
                read_solids(self.occ, path)
