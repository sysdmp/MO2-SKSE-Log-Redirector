# SKSE Log Redirector

[Download on Nexus Mods](https://www.nexusmods.com/skyrimspecialedition/mods/144932)

Some SKSE plugins write logs to a **directory** named `Documents\My Games\Skyrim.INI`.
This Mod Organizer 2 plugin redirects those accesses to the Documents folder of
the game MO2 manages. On Steam, for example, a write to
`Skyrim.INI\SKSE\Example.log` goes to `Skyrim Special Edition\SKSE\Example.log`.

The original issue appeared with Skyrim SE 1.6.1170. Earlier runtimes generally
don't need this workaround. If your logs already land in the right place,
you can skip it.

## Installation

1. Close MO2. If upgrading, move the old redirector and any separate GOG or
   VR workaround scripts outside the plugins folder. Version 0.1.0 combines them.
2. Copy [SKSELogRedirector.py](plugins/SKSELogRedirector.py) into `<MO2>\plugins\`.
3. If a stray `Skyrim.INI` folder exists, inspect it and back it up outside
   `My Games` before testing. Keep any files you need. Leave actual INI files alone.
4. Start MO2 and launch SKSE through it. Check the timestamps of new logs in
   the managed game's `SKSE` folder.

To uninstall, close MO2 and remove the script. The plugin never migrates or
deletes existing files.

## Settings

Under **Settings → Plugins → SKSE Log Redirector**, enable the folder a plugin
**incorrectly uses**. All paths below are relative to `Documents\My Games`.

| Setting | Folder requested by the writer | Default |
| --- | --- | --- |
| `redirect_skyrim_ini` | `Skyrim.INI` | On |
| `redirect_steam` | `Skyrim Special Edition` | Off |
| `redirect_gog` | `Skyrim Special Edition GOG` | Off |
| `redirect_vr` | `Skyrim VR` | Off |

On GOG, enable `redirect_steam` if a plugin writes to the Steam folder.
On Steam, enable `redirect_vr` if a plugin writes to the VR folder.
Leave unused switches off. **Each mapping covers the entire directory tree**,
including INIs and saves. This matters if you play multiple editions.

## Checking redirects

Select **SKSE Log Redirector** in the Plugins tab to see the full destination
path and the routes for your saved settings. Click **OK** and reopen Settings
to refresh the list. A switch for the edition you are running has no effect.

When MO2 requests mappings for a launch, look for `SKSE Log Redirector` in
`logs\mo_interface.log`. Each arrow points from the folder requested by the
writer to the physical folder that receives the output. For example, on GOG:

```text
SKSE Log Redirector: C:\Users\Example\Documents\My Games\Skyrim Special Edition -> C:\Users\Example\Documents\My Games\Skyrim Special Edition GOG
```

These lines report the mappings offered to MO2. Check the actual log files
after launching SKSE to confirm where a particular plugin wrote.

## How it works

Older CommonLib builds can resolve the wrong game function through an
Address Library ID when looking up the log directory. Affected DLLs may
need rebuilding against a corrected library. See the
[STEP discussion](https://stepmodifications.org/forum/topic/19517-sse-161170-or-mo2-now-making-skyrimini-folder/).

The plugin implements MO2's `IPluginFileMapper`. The physical **source** comes
from `managedGame().documentsDirectory()`. Each enabled sibling folder is a
virtual **destination**. [MO2 passes the mapping to USVFS](https://github.com/ModOrganizer2/modorganizer/blob/v2.5.2/src/usvfsconnector.cpp#L207-L215)
recursively with `createTarget` enabled, so new files can be created in the
physical source. The plugin skips the managed folder itself, aliases resolving
to it, and paths occupied by regular files.

Only processes running under MO2's USVFS see the mappings. Launching outside
MO2 or writing from an MO2 plugin during startup bypasses them. Existing files
in a physical alias folder can affect the merged view.

## Credits

Based on [LOOTConfigLoader](https://github.com/Exit-9B/LOOTConfigLoader/blob/main/lootconfigloader/lootconfigmapper.py),
[GameRedirector](https://github.com/LostDragonist/MO2-Plugins/blob/master/src/GameRedirector/GameRedirector.py)
and [Settings Files Mapper](https://github.com/Osmosis-Wrench/Settings-Files-Mapper/blob/main/plugins/SettingsFilesMapper.py).

[MIT License](LICENSE)
