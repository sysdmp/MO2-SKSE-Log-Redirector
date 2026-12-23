# SPDX-License-Identifier: MIT
"""Build the MO2 release archive from the plugin's version."""

import os
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

PLUGIN = Path("plugins/SKSELogRedirector.py")
FILES = (PLUGIN, Path("README.md"), Path("LICENSE"))


def main():
    source = PLUGIN.read_text(encoding="utf-8")
    versions = re.findall(r"mobase\.VersionInfo\((\d+),\s*(\d+),\s*(\d+)\)", source)
    if len(versions) != 1:
        raise SystemExit("Expected one three-part plugin version")
    tag = "v" + ".".join(versions[0])
    if os.getenv("GITHUB_REF_TYPE") == "tag" and os.getenv("GITHUB_REF_NAME") != tag:
        raise SystemExit(f"Plugin version requires tag {tag}")

    archive = f"MO2-SKSE-Log-Redirector-{tag}.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as output:
        for path in FILES:
            output.write(path, path.as_posix())

    with ZipFile(archive) as result:
        if result.namelist() != [path.as_posix() for path in FILES]:
            raise SystemExit("Unexpected archive layout")
        for path in FILES:
            if result.read(path.as_posix()) != path.read_bytes():
                raise SystemExit(f"Content mismatch for {path}")

    print(f"Verified {archive}")
    if output_file := os.getenv("GITHUB_OUTPUT"):
        with open(output_file, "a", encoding="utf-8") as stream:
            print(f"archive={archive}", file=stream)


if __name__ == "__main__":
    main()
