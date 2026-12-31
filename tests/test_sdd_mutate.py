"""`sdd_mutate.py`: what the copy it breaks holds.

Run: python3 -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plugin" / "scripts"))
import sdd_mutate  # noqa: E402


class Copy(unittest.TestCase):
    def test_the_specs_are_copied_and_what_the_agents_keep_is_not(self) -> None:
        self.assertEqual(sdd_mutate.skip("./.sdd", ["agents", "logins", "specs"]), {"agents", "logins"})
        self.assertEqual(sdd_mutate.skip("./src", ["agents", "node_modules"]), {"node_modules"})


if __name__ == "__main__":
    unittest.main()
