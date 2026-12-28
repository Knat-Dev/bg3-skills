"""Save-reading logic on hand-built nodes (no game or save needed)."""
import unittest
from types import SimpleNamespace

from tests import helpers  # noqa: F401
from bg3lib.formats.lsf import Node
from bg3lib.save import dialoglog


def _line(speaker: bytes, kind: bytes, icon: str) -> Node:
    return Node("DialogLogLine", -1, {"DLogLine_SpeakerName": speaker, "DLogLine_Text": b"",
                                      "DLogLine_CharacterType": kind, "Icon": icon})


class DialogLog(unittest.TestCase):
    def test_party_speakers(self):
        save = SimpleNamespace(nodes=[
            _line(b"\x00\x00ResStr_42\x00", b"\x02", "x-_(Icon_Tiefling_Male)"),
            _line(b"\x00\x00ResStr_7\x00", b"\x01", "x-EQ_Laezel_(Icon_Origin_Laezel)"),
            _line(b"\x00\x00ResStr_42\x00", b"\x01", "x-_(Icon_Tiefling_Male)"),   # the player, logged as type 1
            _line(b"\x00\x00ResStr_9\x00", b"\x00", "x-EQP_Jaheira_(Icon_Jaheira)"),
            _line(b"\x00\x00ResStr_5\x00", b"\x00", ""),
        ])
        self.assertEqual([l.speaker for l in dialoglog.lines(save)],
                         [dialoglog.PLAYER, "Laezel", dialoglog.PLAYER, "Jaheira", dialoglog.UNKNOWN])


if __name__ == "__main__":
    unittest.main()
