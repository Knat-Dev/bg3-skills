import unittest

from tests import helpers  # noqa: F401  (sets up the import path)
from bg3lib.formats import lsf, loca, lz4


class Lz4(unittest.TestCase):
    def test_literals_only(self):
        self.assertEqual(lz4.decompress_block(b"\x50hello"), b"hello")

    def test_overlapping_match(self):
        # 3 literals "abc", then a 6-byte match at offset 3 that overlaps its own output
        self.assertEqual(lz4.decompress_block(b"\x32abc\x03\x00"), b"abcabcabc")

    def test_long_literal_run(self):
        data = bytes(range(256)) * 2  # 512 literals: 15 + 255 + 242
        self.assertEqual(lz4.decompress_block(b"\xf0\xff\xf2" + data), data)

    def test_bad_offset_is_an_error(self):
        with self.assertRaises(ValueError):
            lz4.decompress_block(b"\x10a\x05\x00")

    def test_frame_with_raw_block(self):
        frame = lz4.FRAME_MAGIC + b"\x40\x40\x00" + (0x80000003).to_bytes(4, "little") + b"xyz" + b"\0\0\0\0"
        self.assertEqual(lz4.decompress_frame(frame), b"xyz")


class Guid(unittest.TestCase):
    def test_larian_pair_swap_matches_text_form(self):
        # bytes as stored in a save for c7c13742-bacd-460a-8f65-f864fe41f255 (Astarion's GlobalTemplate)
        import uuid
        stored = uuid.UUID("c7c13742-bacd-460a-658f-64f841fe55f2").bytes_le
        self.assertEqual(lsf._guid(stored), "c7c13742-bacd-460a-8f65-f864fe41f255")


class Loca(unittest.TestCase):
    def test_handle_forms(self):
        h = "h1234abcdg0000g1111g2222g333344445555"
        self.assertEqual(loca.handle_of(h + ";2"), h)
        self.assertEqual(loca.handle_of(b"xx" + h.encode() + b"yy"), h)
        self.assertIsNone(loca.handle_of(42))

    def test_strip_markup(self):
        self.assertEqual(loca.strip_markup("<LSTag>Fire</LSTag> damage"), "Fire damage")


class Lsx(unittest.TestCase):
    def test_nodes_and_handles(self):
        from bg3lib.formats import lsx
        doc = b"""<save><region id="R"><node id="root"><children>
            <node id="Feat"><attribute id="Name" type="FixedString" value="Alert"/>
              <attribute id="DisplayName" type="TranslatedString" handle="h1" version="1"/>
              <children><node id="Sub"><attribute id="X" type="uint8" value="2"/></node></children></node>
        </children></node></region></save>"""
        feat, = lsx.nodes(doc, "Feat")
        self.assertEqual(feat.attrs, {"Name": "Alert", "DisplayName": "h1"})
        self.assertEqual(lsx.nodes(doc, "Sub")[0].attrs["X"], "2")


class Honour(unittest.TestCase):
    def test_honour_overrides_are_skipped(self):
        from bg3lib.formats.lspk import Entry
        from bg3lib.game import paks
        def ok(name):
            return paks.balanced(Entry(name, 0, 0, 0, 0, 0))
        self.assertFalse(ok("Public/Honour/Stats/Generated/Data/Spell_Target.txt"))
        self.assertFalse(ok("Public/HonourX/Stats/Generated/Data/Spell_Target.txt"))
        self.assertTrue(ok("Public/GustavX/Stats/Generated/Data/Spell_Target.txt"))


if __name__ == "__main__":
    unittest.main()
