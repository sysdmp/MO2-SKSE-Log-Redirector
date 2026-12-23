# SPDX-License-Identifier: MIT
# Based on LOOTConfigLoader, GameRedirector and Settings Files Mapper.
# https://github.com/Exit-9B/LOOTConfigLoader/blob/main/lootconfigloader/lootconfigmapper.py
# https://github.com/LostDragonist/MO2-Plugins/blob/master/src/GameRedirector/GameRedirector.py
# https://github.com/Osmosis-Wrench/Settings-Files-Mapper/blob/main/plugins/SettingsFilesMapper.py

"""Expose the managed game's Documents directory at misplaced Skyrim paths."""

from pathlib import Path

import mobase


# Setting key, virtual folder under My Games, enabled by default.
REDIRECTS = (
    ("redirect_skyrim_ini", "Skyrim.INI", True),
    ("redirect_steam", "Skyrim Special Edition", False),
    ("redirect_gog", "Skyrim Special Edition GOG", False),
    ("redirect_vr", "Skyrim VR", False),
)


class SKSELogRedirector(mobase.IPluginFileMapper):
    def init(self, organizer):
        self._organizer = organizer
        return True

    def name(self):
        return "SKSE Log Redirector"

    def author(self):
        return "sysdmp"

    def description(self):
        return (
            "Redirect misplaced SKSE output to the managed game's Documents folder. "
            "Each switch maps an entire folder."
        )

    def version(self):
        return mobase.VersionInfo(0, 1, 0)

    def enabledByDefault(self):
        return True

    def settings(self):
        return [
            mobase.PluginSetting(
                key,
                f"Redirect My Games/{folder} to the managed game's Documents folder. "
                "Ignored if this is already the managed folder.",
                default,
            )
            for key, folder, default in REDIRECTS
        ]

    def mappings(self):
        game = self._organizer.managedGame()
        if not game or game.gameName() not in ("Skyrim Special Edition", "Skyrim VR"):
            return []

        docs = Path(game.documentsDirectory().absolutePath())
        if not docs.is_absolute() or not docs.name or docs.is_file():
            return []

        result = []
        for key, folder, _ in REDIRECTS:
            if not self._organizer.pluginSetting(self.name(), key):
                continue

            alias = docs.parent / folder
            if alias == docs or alias.is_file() or alias.resolve() == docs.resolve():
                continue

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
