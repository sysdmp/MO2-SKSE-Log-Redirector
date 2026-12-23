# SPDX-License-Identifier: MIT
"""Check mapping contracts without loading MO2 or touching Documents."""

import runpy
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

PLUGIN = Path(__file__).parent / "plugins" / "SKSELogRedirector.py"
STEAM = "Skyrim Special Edition"
GOG = "Skyrim Special Edition GOG"
VR = "Skyrim VR"


class RedirectorTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        api = SimpleNamespace(
            IPluginFileMapper=object,
            Mapping=SimpleNamespace,
            PluginSetting=lambda *args: args,
        )
        self.messages = []
        qt = SimpleNamespace(qInfo=self.messages.append)
        with patch.dict(sys.modules, {"mobase": api, "PyQt6.QtCore": qt}):
            self.plugin = runpy.run_path(str(PLUGIN))["createPlugin"]()

    def mappings(self, edition, name=STEAM, **settings):
        self.messages.clear()
        docs = SimpleNamespace(absolutePath=lambda: str(self.root / edition))
        game = SimpleNamespace(gameName=lambda: name, documentsDirectory=lambda: docs)
        values = {key: default for key, _, default in self.plugin.settings()}
        values.update(settings)

        def setting(plugin, key):
            self.assertEqual(plugin, "SKSE Log Redirector")
            return values[key]

        organizer = SimpleNamespace(managedGame=lambda: game, pluginSetting=setting)
        self.assertTrue(self.plugin.init(organizer))
        return self.plugin.mappings()

    def test_defaults(self):
        for edition in (STEAM, GOG, VR):
            maps = self.mappings(edition, VR if edition == VR else STEAM)
            self.assertEqual(len(maps), 1)
            self.assertEqual(Path(maps[0].source), self.root / edition)
            self.assertEqual(Path(maps[0].destination), self.root / "Skyrim.INI")
            self.assertTrue(maps[0].isDirectory and maps[0].createTarget)
        self.assertFalse(list(self.root.iterdir()))

    def test_switch_combinations(self):
        routes = [
            ("redirect_skyrim_ini", "Skyrim.INI"),
            ("redirect_steam", STEAM),
            ("redirect_gog", GOG),
            ("redirect_vr", VR),
        ]
        for edition in (STEAM, GOG, VR):
            for bits in range(16):
                flags = {key: bool(bits & (1 << i)) for i, (key, _) in enumerate(routes)}
                with self.subTest(edition=edition, flags=flags):
                    maps = self.mappings(edition, VR if edition == VR else STEAM, **flags)
                    expected = [
                        self.root / alias
                        for key, alias in routes
                        if flags[key] and alias != edition
                    ]
                    self.assertEqual([Path(m.destination) for m in maps], expected)
                    target = self.root / edition
                    summary = self.plugin.description()
                    self.assertIn(f"Destination: {target}\n", summary)
                    labels = [f"{alias.name} → {edition}" for alias in expected]
                    self.assertEqual(summary.splitlines()[3:], labels or ["None"])
                    messages = [
                        f"SKSE Log Redirector: {alias} -> {target}" for alias in expected
                    ]
                    self.assertEqual(
                        self.messages,
                        messages or [f"SKSE Log Redirector: no redirects for {target}"],
                    )
                    for mapping in maps:
                        self.assertEqual(Path(mapping.source), self.root / edition)
                        self.assertTrue(mapping.isDirectory and mapping.createTarget)
        self.assertFalse(list(self.root.iterdir()))

    def test_real_ini_and_unrelated_game(self):
        ini = self.root / "Skyrim.INI"
        ini.write_text("keep")
        self.assertFalse(self.mappings(STEAM))
        self.assertNotIn("Skyrim.INI", self.plugin.description())
        self.assertFalse(self.mappings(STEAM, "Fallout 4", redirect_vr=True))
        self.assertIn("Destination unavailable", self.plugin.description())
        self.assertEqual(self.messages, [])
        self.assertEqual(ini.read_text(), "keep")

    def test_description_before_init(self):
        self.assertIn("Destination unavailable", self.plugin.description())
        self.assertEqual(self.messages, [])

    def test_saved_settings_refresh_without_logging(self):
        settings = {"redirect_vr": False}
        game = SimpleNamespace(
            gameName=lambda: STEAM,
            documentsDirectory=lambda: SimpleNamespace(absolutePath=lambda: str(self.root / STEAM)),
        )
        self.plugin.init(SimpleNamespace(
            managedGame=lambda: game,
            pluginSetting=lambda _, key: settings.get(key, False),
        ))
        self.assertTrue(self.plugin.description().endswith("None"))
        settings["redirect_vr"] = True
        self.assertIn(f"{VR} → {STEAM}", self.plugin.description())
        self.assertEqual(self.messages, [])

    def test_missing_game(self):
        self.plugin.init(SimpleNamespace(managedGame=lambda: None))
        self.assertEqual(self.plugin.mappings(), [])

    def test_managed_path_is_file(self):
        (self.root / STEAM).write_text("keep")
        self.assertEqual(self.mappings(STEAM), [])
