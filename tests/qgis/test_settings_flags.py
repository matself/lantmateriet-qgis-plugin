#! python3  # noqa E265

"""
Usage from the repo root folder:

.. code-block:: bash
    python -m unittest tests.qgis.test_settings_flags
"""

import os
import tempfile
import unittest
from dataclasses import fields
from unittest.mock import patch

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import QSettings

from lantmateriet_qgis.core import settings as settings_module
from lantmateriet_qgis.core.settings import Settings

FLAGS = [f.name for f in fields(Settings) if f.name.endswith("_enabled")]


class TestLoadFlags(unittest.TestCase):
    """Test that enabled flags survive a round trip through an ini file."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "settings.ini")

        class TmpSettings(QgsSettings):
            def __init__(self):
                super().__init__(path, QSettings.Format.IniFormat)

        self.settings_class = TmpSettings
        patcher = patch.object(settings_module, "QgsSettings", TmpSettings)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _store_as_text(self, value: str):
        """Store every flag the way it reads back from an ini file."""
        settings = self.settings_class()
        settings.beginGroup("lantmateriet", QgsSettings.Section.Plugins)
        for name in FLAGS:
            settings.setValue(name, value)
        settings.sync()

    def test_false_is_disabled(self):
        self._store_as_text("false")
        loaded = Settings.load_from_settings()
        self.assertEqual([n for n in FLAGS if getattr(loaded, n)], [])

    def test_true_is_enabled(self):
        self._store_as_text("true")
        loaded = Settings.load_from_settings()
        self.assertEqual([n for n in FLAGS if not getattr(loaded, n)], [])

    def test_unset_is_disabled(self):
        loaded = Settings.load_from_settings()
        self.assertEqual([n for n in FLAGS if getattr(loaded, n)], [])


if __name__ == "__main__":
    unittest.main()
