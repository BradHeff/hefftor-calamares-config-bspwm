"""Exercise the pre-partition decision in both installer modes without a disk."""
from pathlib import Path
from unittest.mock import Mock, patch
from types import SimpleNamespace
import runpy
import sys
import yaml

for folder in Path(__file__).resolve().parents[1].glob("calamares-*/modules"):
    config = yaml.safe_load((folder / "packagechooser-kernel.conf").read_text())
    assert config["default"] == "kernel-zen"
    assert yaml.safe_load((folder / "packages.conf").read_text())["update_system"]
    for package, responses, error in [
        ("linux-zen", [0], None),
        ("linux", [0, 1], "Package servers unavailable"),
        ("linux", [0, 0, 1], "Package selection cannot be installed"),
        ("linux", [0, 0, 0], None),
    ]:
        state = {"packageOperations": [{"install": [package]}]}
        storage = SimpleNamespace(contains=state.__contains__, value=state.get, insert=state.__setitem__)
        sys.modules["libcalamares"] = SimpleNamespace(globalstorage=storage, utils=Mock())
        run = runpy.run_path(str(folder / "packagecheck/main.py"))["run"]
        with patch("subprocess.run", side_effect=[
            SimpleNamespace(stdout="linux-zen", stderr="test", returncode=rc)
            for rc in responses
        ]) as cmd:
            result = run()
            assert (result[0] if result else None) == error
            assert cmd.call_count == len(responses)
            if len(responses) == 1:
                assert not state["packageOperations"] and not state["hasInternet"]
            if len(responses) == 3:
                assert cmd.call_args.args[0] == ["pacman", "-Sup", "--needed", "--noconfirm", "--", package]
    print(folder.parent.name, "passed")
