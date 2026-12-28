import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "lib"))
sys.dont_write_bytecode = True


def game_available() -> bool:
    try:
        from bg3lib import config
        return (config.data_dir() / "Gustav.pak").is_file()
    except SystemExit:
        return False
