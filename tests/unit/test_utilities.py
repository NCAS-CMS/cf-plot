import logging
import unittest

import cfplot as cfp


class LogLevelTest(unittest.TestCase):
    """Tests for cfp.log_level."""

    def setUp(self):
        self.logger = logging.getLogger("cfplot")
        self.cf_logger = logging.getLogger("cf")

        self.original_level = self.logger.level
        self.original_cf_level = self.cf_logger.level

    def tearDown(self):
        self.logger.setLevel(self.original_level)
        self.cf_logger.setLevel(self.original_cf_level)

    def test_get_level(self):
        """Test getting the current effective logging level."""
        self.logger.setLevel(logging.WARNING)

        self.assertEqual(cfp.log_level(), "WARNING")

    def test_set_level(self):
        """Test setting the logging level."""
        self.logger.setLevel(logging.WARNING)

        previous_level = cfp.log_level(logging.DEBUG)

        self.assertEqual(previous_level, "WARNING")
        self.assertEqual(self.logger.level, logging.DEBUG)

    def test_set_level_string(self):
        """Test setting the logging level using a string."""
        cfp.log_level("INFO")

        self.assertEqual(self.logger.level, logging.INFO)

    def test_set_level_integer(self):
        """Test setting the logging level using an integer."""
        cfp.log_level(10)

        self.assertEqual(self.logger.level, logging.DEBUG)

    def test_set_dependency_level(self):
        """Test setting the logging level for dependencies."""
        self.logger.setLevel(logging.WARNING)
        self.cf_logger.setLevel(logging.WARNING)

        previous_level = cfp.log_level(logging.DEBUG, dependencies=True)

        self.assertEqual(previous_level, "WARNING")
        self.assertEqual(self.logger.level, logging.DEBUG)
        self.assertEqual(self.cf_logger.level, logging.DEBUG)

    def test_dependencies_unchanged_by_default(self):
        """Test that dependency levels are unchanged by default."""
        self.cf_logger.setLevel(logging.ERROR)

        cfp.log_level(logging.DEBUG)

        self.assertEqual(self.cf_logger.level, logging.ERROR)
