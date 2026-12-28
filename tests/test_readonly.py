"""The plugin's promise: game files and saves are never written. Enforced by reading the code."""
import re
import unittest

from tests import helpers

# Anything that could create, change or delete a file. Only fsio.py may write, and only into the cache.
WRITES = re.compile(
    r"""open\([^)]*['"][^'"]*[wax+][^'"]*['"]|\.write_(text|bytes)\(|os\.(remove|unlink|rename|rmdir|truncate)\("""
    r"""|shutil\.(rmtree|move|copy(file)?)\(|\.unlink\(|\.rmdir\(|\.rename\(""")
ALLOWED = {"fsio.py"}


class ReadOnly(unittest.TestCase):
    def test_only_fsio_writes(self):
        offenders = []
        for path in (helpers.ROOT / "lib").rglob("*.py"):
            if path.name in ALLOWED:
                continue
            for n, line in enumerate(path.read_text().splitlines(), 1):
                if WRITES.search(line):
                    offenders.append(f"{path.relative_to(helpers.ROOT)}:{n}: {line.strip()}")
        self.assertEqual(offenders, [], "only fsio.py may write files")

    def test_cache_refuses_paths_outside_it(self):
        from bg3lib import fsio  # refusals raise before anything is created
        for bad in ("../escape.pkl", "/etc/passwd", "a/../../escape"):
            with self.assertRaises(SystemExit):
                fsio.cache_path(bad)


if __name__ == "__main__":
    unittest.main()
