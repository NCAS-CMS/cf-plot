import logging
import unittest

import cf

import cfplot as cfp


class LogLevelTest(unittest.TestCase):
    """Tests for cfp.log_level."""

    def setUp(self):
        self.logger = logging.getLogger("cfplot")

        self.original_level = self.logger.level
        self.original_cf_level = cf.log_level()

    def tearDown(self):
        self.logger.setLevel(self.original_level)
        cf.log_level(self.original_cf_level)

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
        """Test setting the logging level for cf-python."""
        cfp.log_level(logging.DEBUG, dependencies=True)

        self.assertEqual(str(cf.log_level()), "DEBUG")
        self.assertEqual(self.logger.level, logging.DEBUG)

    def test_set_dependency_level_string(self):
        """Test setting the cf-python logging level using a string."""
        cfp.log_level("INFO", dependencies=True)

        self.assertEqual(str(cf.log_level()), "INFO")

    def test_dependencies_unchanged_by_default(self):
        """Test that cf-python logging is unchanged by default."""
        cf.log_level("WARNING")

        cfp.log_level(logging.DEBUG)

        self.assertEqual(str(cf.log_level()), "WARNING")
