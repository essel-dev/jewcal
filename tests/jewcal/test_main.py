"""Unittests for jewcal.__main__."""

import sys
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from src.jewcal.__main__ import main


class MainTestCase(TestCase):
    """Unittests for __main__."""

    def test_main(self) -> None:
        """Test main()."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main()

        self.assertIn('Today is', output.getvalue())
        self.assertIn("'jewish_date': {'year':", output.getvalue())
        self.assertIn("'events': {'shabbos':", output.getvalue())
