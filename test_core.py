# Created and owned by Shoukhin.
import unittest
from pathlib import Path
import core
class Tests(unittest.TestCase):
    def setUp(self):self.table=core.load(Path(__file__).with_name("example-catalog.json"))
    def test_default_filter(self):self.assertEqual(core.search(self.table,"storage")["total_matches"],1)
    def test_all(self):self.assertEqual(core.search(self.table,"storage",read_only=False)["total_matches"],2)
    def test_lookup(self):self.assertTrue(core.lookup(self.table,"demo-status")["found"])
    def test_missing(self):self.assertFalse(core.lookup(self.table,"missing")["found"])
    def test_cutoff(self):self.assertEqual(len(core.search(self.table,"storage",1,False)["matches"]),1)
    def test_unknown(self):self.assertEqual(core.search(self.table,"network")["matches"],[])
    def test_bad_catalog(self):
        with self.assertRaises(ValueError):core.catalog({"tools":[self.table["demo-status"]]*2})
    def test_invalid(self):
        for q,k in (("",1),("storage",0),("storage",True)):
            with self.assertRaises(ValueError):core.search(self.table,q,k)
