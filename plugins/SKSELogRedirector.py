# SPDX-License-Identifier: MIT
# Based on LOOTConfigLoader, GameRedirector and Settings Files Mapper.
# https://github.com/Exit-9B/LOOTConfigLoader/blob/main/lootconfigloader/lootconfigmapper.py
# https://github.com/LostDragonist/MO2-Plugins/blob/master/src/GameRedirector/GameRedirector.py
# https://github.com/Osmosis-Wrench/Settings-Files-Mapper/blob/main/plugins/SettingsFilesMapper.py

"""Expose the managed game's Documents directory at misplaced Skyrim paths."""

from pathlib import Path

import mobase
from PyQt6.QtCore import qInfo


# Setting key, virtual folder under My Games, default, help text.
REDIRECTS = (
    (
        "redirect_skyrim_ini", "Skyrim.INI", True,
        "Redirect output written to the Skyrim.INI folder under My Games.",
    ),
    (
        "redirect_steam", "Skyrim Special Edition", False,
        "Redirect misplaced Steam output when running GOG or VR.",
    ),
    (
        "redirect_gog", "Skyrim Special Edition GOG", False,
        "Redirect misplaced GOG output when running Steam or VR.",
    ),
    (
        "redirect_vr", "Skyrim VR", False,
        "Redirect misplaced VR output when running Steam or GOG.",
    ),
)


class SKSELogRedirector(mobase.IPluginFileMapper):
    _organizer = None

    def init(self, organizer):
        self._organizer = organizer
        return True

    def name(self):
        return "SKSE Log Redirector"

    def author(self):
        return "sysdmp"

    def description(self):
        summary = "Redirect misplaced SKSE output. Each switch maps an entire folder."
        docs, aliases = self._routes()
        if docs is None:
            return summary + "\nDestination unavailable."
        routes = "\n".join(f"{alias.name} → {docs.name}" for alias in aliases)
        return (
            f"{summary}\nDestination: {docs}\n"
            f"Redirects (saved settings):\n{routes or 'None'}"
        )

    def version(self):
        return mobase.VersionInfo(0, 2, 0)

    def enabledByDefault(self):
        return True

    def settings(self):
        return [
            mobase.PluginSetting(key, help_text, default)
            for key, _, default, help_text in REDIRECTS
        ]

    def _routes(self):
        if self._organizer is None:
            return None, []

        game = self._organizer.managedGame()
        if not game or game.gameName() not in ("Skyrim Special Edition", "Skyrim VR"):
            return None, []

        docs = Path(game.documentsDirectory().absolutePath())
        if not docs.is_absolute() or not docs.name or docs.is_file():
            return None, []

        aliases = []
        for key, folder, _, _ in REDIRECTS:
            if not self._organizer.pluginSetting(self.name(), key):
                continue

            alias = docs.parent / folder
            if alias == docs or alias.is_file() or alias.resolve() == docs.resolve():
                continue

            aliases.append(alias)
        return docs, aliases

    def mappings(self):
        docs, aliases = self._routes()
        if docs is None:
            return []

        if not aliases:
            qInfo(f"{self.name()}: no redirects for {docs}")
            return []

        result = []
        for alias in aliases:
            qInfo(f"{self.name()}: {alias} -> {docs}")
            # USVFS exposes the physical source at the virtual destination.
            mapping = mobase.Mapping()
            mapping.source = docs.as_posix()
            mapping.destination = alias.as_posix()
            mapping.isDirectory = True
            mapping.createTarget = True
            result.append(mapping)

        return result


def createPlugin():
    return SKSELogRedirector()
