import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import utils.aoc as aoc


class AocInputTests(unittest.TestCase):
    def use_input(self, text):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        patcher = patch("utils.input.input_path", return_value=Path(tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_lines_and_read_strip_trailing_whitespace(self):
        self.use_input("a b\nc\n\n")
        self.assertEqual(aoc.read(), "a b\nc")
        self.assertEqual(aoc.lines(), ["a b", "c"])

    def test_sections(self):
        self.use_input("1\n2\n\n3 4\n5\n")
        self.assertEqual(aoc.sections(), [["1", "2"], ["3 4", "5"]])

    def test_ints(self):
        self.assertEqual(aoc.ints("x=-3, y=14..20"), [-3, 14, 20])
        self.use_input("p=1,-2 v=3\n")
        self.assertEqual(aoc.ints(), [1, -2, 3])

    def test_regex_without_groups(self):
        self.use_input("a1b22\nc333\n")
        self.assertEqual(aoc.regex(r"\d+"), [["1", "22"], ["333"]])
        self.assertEqual(aoc.regex(r"\d+", int), [[1, 22], [333]])

    def test_regex_with_groups(self):
        self.use_input("a -> 3, b -> 4\nc -> 5\n")
        self.assertEqual(
            aoc.regex(r"(\w) -> (\d)"), [[("a", "3"), ("b", "4")], [("c", "5")]]
        )
        self.assertEqual(aoc.regex(r"-> (\d)", int), [[3, 4], [5]])


if __name__ == "__main__":
    unittest.main()
