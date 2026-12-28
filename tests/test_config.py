"""Settings resolve env var first, then config.toml, then the platform default."""
import os
import unittest
from pathlib import Path
from unittest import mock

from tests import helpers  # noqa: F401
from bg3lib import config


class Config(unittest.TestCase):
    def tearDown(self):
        config.profile_dir.cache_clear()

    def test_profile_dir_env_wins(self):
        config.profile_dir.cache_clear()
        with mock.patch.dict(os.environ, {"BG3_PROFILE_DIR": "~/x/profiles"}):
            self.assertEqual(config.profile_dir(), Path.home() / "x" / "profiles")

    def test_profile_dir_default_beside_config(self):
        config.profile_dir.cache_clear()
        with mock.patch.dict(os.environ, {}, clear=False), mock.patch.object(config, "_file", return_value={}):
            os.environ.pop("BG3_PROFILE_DIR", None)
            self.assertEqual(config.profile_dir(), config._config_home() / "profiles")


if __name__ == "__main__":
    unittest.main()
