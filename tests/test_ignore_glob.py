import tempfile
import unittest
from pathlib import Path

from src.dirtree import is_ignored, parse_ignores


class IgnoreGlobTest(unittest.TestCase):
    def test_repeated_flags_are_flattened(self):
        patterns = parse_ignores(['.git, node_modules', '*.pyc', '.git'])
        self.assertEqual(patterns, ('.git', 'node_modules', '*.pyc'))

    def test_relative_glob_matches_nested_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / 'cache' / 'build'
            nested.mkdir(parents=True)
            artifact = nested / 'bundle.js'
            artifact.write_text('x')
            self.assertTrue(is_ignored(artifact, root, ('cache/*/bundle.js',)))
            self.assertFalse(is_ignored(artifact, root, ('dist/*',)))


if __name__ == '__main__':
    unittest.main()
