import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from corpus_audit import check_overlap, load, normalized, shingles, split, summary, validate_record


def doc(i, **kwargs):
    return dict(id=str(i), text=f"Texte {i}", family=str(i), source="fixture", license="CC0-1.0") | kwargs


class CorpusAuditTests(unittest.TestCase):
    def test_unicode_normalization(self):
        self.assertEqual(normalized("Été"), normalized("E\u0301te\u0301"))
        self.assertEqual(normalized("  TEXTE\n X  "), "texte x")

    def test_portable_license_policy(self):
        for row in (doc(1,license="unknown"), doc(1,source=""), []):
            with self.assertRaises(ValueError):
                validate_record(row)
        self.assertEqual(validate_record(doc(1,license="MIT"), {"MIT"})["license"],"MIT")

    def test_exact_duplicates_and_disjoint_families(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            p=Path(temp_dir)/"corpus.jsonl"
            rows=[doc(i) for i in range(10)]+[doc(10,text=" TEXTE 1 ",family="1")]
            p.write_text("\n".join(map(json.dumps,rows)),encoding="utf-8")
            accepted=load(p)
            self.assertEqual(len(accepted),10)
            groups=split(accepted)
            self.assertEqual(split(accepted),groups)
            families=[{d["family"] for d in ds} for ds in groups]
            self.assertFalse(families[0]&families[1] or families[0]&families[2] or families[1]&families[2])
            self.assertEqual(sum(p["documents"] for p in summary(groups).values()),10)

    def test_conflicting_families_and_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            p=Path(temp_dir)/"corpus.jsonl"
            for rows in ([doc(1),doc(2,text=" TEXTE 1 ")], [doc(1),doc(1)]):
                p.write_text("\n".join(map(json.dumps,rows)),encoding="utf-8")
                with self.assertRaises(ValueError): load(p)

    def test_overlap_and_unrelated(self):
        text = "un deux trois quatre cinq six sept huit neuf dix"
        with self.assertRaisesRegex(ValueError,"Documents proches"):
            check_overlap([[doc(1,text=text)],[doc(2,text=text+" onze")]])
        check_overlap([[doc(1,text=text)],[doc(2,text="autre exemple de document bien distinct")]])

    def test_short_documents_and_ngram_size(self):
        self.assertEqual(shingles("a b c"),set())
        same=[[doc(1,text="a b c")],[doc(2,text="a b c")]]
        check_overlap(same)
        with self.assertRaises(ValueError): check_overlap(same,ngram_size=3)
        for kwargs in ({"threshold":0}, {"ngram_size":0}, {"threshold":float("nan")}):
            with self.assertRaises(ValueError): check_overlap(same,**kwargs)

    def test_minimum_families(self):
        with self.assertRaisesRegex(ValueError,"trois familles"): split([doc(1),doc(2)])

    def test_cli_read_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            p=Path(temp_dir)/"corpus.jsonl"
            p.write_text("\n".join(map(json.dumps,[doc(i) for i in range(6)])),encoding="utf-8")
            before=p.read_bytes()
            result=subprocess.run([sys.executable,str(ROOT/"corpus_audit.py"),str(p)],
                                  check=True,capture_output=True,text=True)
            output=json.loads(result.stdout)
            self.assertEqual(sum(p["documents"] for p in output.values()),6)
            self.assertEqual(p.read_bytes(),before)


if __name__ == "__main__":
    unittest.main()
