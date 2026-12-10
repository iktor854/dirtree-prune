import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.dirtree import Options, human_size, is_ignored, main, parse_ignores, render


class HelperTest(unittest.TestCase):
    def test_parse_ignores_splits_and_dedupes(self):
        self.assertEqual(parse_ignores(['.git, node_modules', '.git', '*.pyc']), ('.git', 'node_modules', '*.pyc'))

    def test_human_size(self):
        self.assertEqual(human_size(0), '0 B')
        self.assertEqual(human_size(1024), '1.0 KB')

    def test_is_ignored_matches_name_and_relative_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build = root / 'build'
            build.mkdir()
            artifact = build / 'cache.bin'
            artifact.write_text('x')
            self.assertTrue(is_ignored(build, root, ('build',)))
            self.assertTrue(is_ignored(artifact, root, ('build/*.bin',)))
            self.assertFalse(is_ignored(artifact, root, ('dist',)))


class RenderTest(unittest.TestCase):
    def make_tree(self, root: Path) -> None:
        (root / 'src').mkdir()
        (root / 'src' / 'app.py').write_text('print(ok)')
        (root / 'node_modules').mkdir()
        (root / 'node_modules' / 'pkg.js').write_text('x' * 2048)
        (root / 'README.md').write_text('# demo')

    def test_render_hides_ignored_and_large_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_tree(root)
            opts = Options(root=root, max_depth=3, ignores=('node_modules',), max_file_size=1024, show_sizes=True)
            output, stats = render(opts)
            self.assertIn('README.md', output)
            self.assertIn('app.py', output)
            self.assertNotIn('node_modules', output)
            self.assertEqual(stats.files, 2)
            self.assertEqual(stats.dirs, 1)

    def test_depth_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a' / 'b' / 'c').mkdir(parents=True)
            (root / 'a' / 'b' / 'c' / 'deep.txt').write_text('x')
            opts = Options(root=root, max_depth=1, ignores=(), max_file_size=None, show_sizes=False)
            output, stats = render(opts)
            self.assertIn('a/', output)
            self.assertNotIn('b/', output)
            self.assertEqual(stats.dirs, 1)


class CliTest(unittest.TestCase):
    def test_main_counts_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'one.txt').write_text('abc')
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([str(root), '--depth', '1', '--counts-only'])
            self.assertEqual(code, 0)
            self.assertIn('1 files', buffer.getvalue())

    def test_depth_rejects_negative(self):
        with self.assertRaises(SystemExit):
            main(['.', '--depth', '-1'])


if __name__ == '__main__':
    unittest.main()
