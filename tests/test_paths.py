import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.paths import ROOT, PortableStream, load_env, portable, portable_text, resolve_path, create_run_directory
from src.data.sift1m import write_json


class PathsTest(unittest.TestCase):
    def test_project_path_round_trip_and_json(self):
        path = ROOT / "data" / "a file.npy"
        encoded = portable(str(path))
        self.assertNotIn(str(ROOT), encoded)
        self.assertEqual(encoded, "data/a file.npy")
        self.assertEqual(resolve_path(encoded), path)
        self.assertEqual(resolve_path("data/a file.npy"), path)
        self.assertEqual(portable({"src\\paths.py": "outputs\\reference\\summary.json"}),
                         {"src/paths.py": "outputs/reference/summary.json"})
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "metadata.json"
            write_json(output, {"nested": [{"path": str(path)}]})
            self.assertEqual(json.loads(output.read_text())["nested"][0]["path"], encoded)

    def test_literal_env_and_existing_environment_priority(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict("os.environ", {"TEST_ROOT": "keep"}):
            env = Path(temp) / ".env"
            env.write_text('TEST_ROOT=replace\nOTHER_ROOT="C:/sample folder"\n', encoding="utf-8")
            load_env(env)
            import os
            self.assertEqual(os.environ["TEST_ROOT"], "keep")
            self.assertEqual(os.environ["OTHER_ROOT"], "C:/sample folder")

    def test_console_and_prefix_boundary(self):
        stream = io.StringIO()
        PortableStream(stream).write(f"Saved {ROOT}/outputs/result.json")
        self.assertNotIn(str(ROOT), stream.getvalue())
        self.assertEqual(portable_text(str(ROOT) + "-another"), str(ROOT) + "-another")

    def test_missing_variable_is_not_silently_resolved(self):
        with self.assertRaisesRegex(ValueError, "Missing path variable"):
            resolve_path("${UNCONFIGURED_TEST_ROOT}/data")

    def test_readable_runs_never_overwrite_or_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(create_run_directory(temp).name, "run-001")
            self.assertEqual(create_run_directory(temp).name, "run-002")
            self.assertEqual(create_run_directory(temp, "reproduce-01").name, "reproduce-01")
            with self.assertRaises(FileExistsError):
                create_run_directory(temp, "reproduce-01")
            for name in ("../outside", "a/b", "", ".."):
                with self.assertRaises(ValueError):
                    create_run_directory(temp, name)


if __name__ == "__main__":
    unittest.main()
