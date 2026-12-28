"""Worn vs carried gear from a hand-built LSMF snapshot (no game or save needed)."""
import struct
import unittest

from tests import helpers  # noqa: F401
from bg3lib.formats import lsmf
from bg3lib.formats.lsf import Node
from bg3lib.save import equipment

B = lsmf.BASE
HEAP = 4096  # absolute start of the heap, past any test pool


class Snapshot:
    """Lays out an LSMF blob: header, entity id pool, heap (strings, arrays, small records), rows, index, schema."""

    def __init__(self, entities: int):
        self.n = entities
        self.pool = [struct.pack("<QQ", 0x1000 + i, 0xABCD) for i in range(entities)]
        self.heap = bytearray()
        self.types: list[tuple[str, int, list[int], list[bytes]]] = []

    def _pool_end(self) -> int:
        return 88 + 16 * len(self.pool)

    def ref(self, entity: int) -> int:
        """A reference as rows store it: the offset of a pool row holding the entity's id (a copy, like the game)."""
        self.pool.append(self.pool[entity])
        return 88 + 16 * (len(self.pool) - 1) - B

    def put(self, data: bytes) -> int:
        """Heap bytes (strings, arrays, small records); returns the offset rows store for them."""
        self.heap += data
        return HEAP + len(self.heap) - len(data) - B

    def add(self, name: str, size: int, owners: list[int], rows: list[bytes]):
        self.types.append((name, size, owners, rows))

    def build(self) -> bytes:
        assert self._pool_end() <= HEAP
        d = bytearray(HEAP) + self.heap
        types = [("core.v0.Level", 1, [], []), (lsmf.ENTITY_ID, 16, [], self.pool)] + self.types
        rows_at = []
        for _n, size, _o, rows in types:
            rows_at.append(len(d) if rows is not self.pool else 88)
            if rows is not self.pool:
                d += b"".join(rows)
        owners_at = []
        for _n, _s, owners, _r in types:
            owners_at.append(len(d))
            d += struct.pack(f"<{len(owners)}I", *owners)
        index_at = len(d)
        for t, (_n, _s, owners, _r) in enumerate(types):
            s = owners_at[t] - B if owners else lsmf.NONE
            d += struct.pack("<4Q", s, s + 4 * len(owners) if owners else lsmf.NONE, t, len(owners))
        index_end = len(d)
        schema_at = len(d)
        names = b"\0" + b"".join(n.encode() for n, *_ in types)
        d += names + b"\0" * ((-len(names)) % 8)
        off = 1
        for t, (n, size, _o, rows) in enumerate(types):
            d += struct.pack("<QQQIIQQ", off, len(n), 0, size, 0, len(rows), rows_at[t] - B)
            off += len(n)
        d[88:88 + 16 * len(self.pool)] = b"".join(self.pool)
        d[0:4] = lsmf.MAGIC
        struct.pack_into("<Q", d, 16, schema_at - B)
        struct.pack_into("<4Q", d, 56, 40, self._pool_end() - B, index_at - B, index_end - B)
        return bytes(d)


def _snapshot() -> bytes:
    # 0 the character, 1 its bag, 2 its equipment, 3 ring (worn, Ring2), 4 sword (bag), 5 pouch (bag),
    # 6 the pouch's inventory, 7 potion (in the pouch), 8 a second ring with the same template (bag)
    s = Snapshot(9)
    refs = {e: s.ref(e) for e in (1, 2, 6)}
    member = {3: (2, 12), 4: (1, 0), 5: (1, 1), 7: (6, 0), 8: (1, 2)}
    member_rows = {e: s.put(struct.pack("<Qq", refs[inv], slot)) for e, (inv, slot) in member.items()}
    kind_bag, kind_equip = s.put(struct.pack("<Q", 0)), s.put(struct.pack("<Q", equipment.EQUIPMENT))
    owned_by_char = s.put(struct.pack("<2Q", refs[1], refs[2]))
    owned_by_pouch = s.put(struct.pack("<Q", refs[6]))
    tmpl = {0: "char-t", 3: "ring-t", 4: "sword-t", 5: "pouch-t", 7: "potion-t", 8: "ring-t"}
    tmpl_rows = {e: s.put(t.encode()) for e, t in tmpl.items()}
    s.add(equipment.PLAYER, 1, [0], [b"\0"])
    s.add(equipment.TEMPLATE, 24, sorted(tmpl), [struct.pack("<QQQ", tmpl_rows[e], len(tmpl[e]), 0) for e in sorted(tmpl)])
    s.add(equipment.ITEM, 1, [3, 4, 5, 7, 8], [b"\0"] * 5)
    s.add(equipment.OWNER, 24, [0, 5], [struct.pack("<3Q", owned_by_char, owned_by_char + 16, refs[1]),
                                       struct.pack("<3Q", owned_by_pouch, owned_by_pouch + 8, refs[6])])
    s.add(equipment.MEMBER, 8, sorted(member), [struct.pack("<Q", member_rows[e]) for e in sorted(member)])
    s.add(equipment.STORY, 1, [8], [b"\0"])
    s.add(equipment.DATA, 16, [1, 2, 6], [struct.pack("<QQ", kind_bag, 0xFFFF), struct.pack("<QQ", kind_equip, 19),
                                          struct.pack("<QQ", kind_bag, 0xFFFF)])
    return s.build()


def _item(template: str, stat: str) -> Node:
    return Node("Item", -1, {"CurrentTemplate": template, "Stats": stat})


class Equipment(unittest.TestCase):
    def test_slot_names_follow_the_game_list(self):
        self.assertEqual(equipment.slot_name(12), "Ring2")
        self.assertEqual(equipment.slot_name(4), "Melee Offhand Weapon")
        self.assertEqual(equipment.slot_name(40), "slot 40")

    def test_worn_carried_and_nested(self):
        nodes = [_item("ring-t", "RING_A"), _item("sword-t", "SWORD"), _item("pouch-t", "POUCH"),
                 _item("potion-t", "POTION"), _item("ring-t", "RING_B"),
                 Node("NewAge", -1, {"NewAge": _snapshot()})]
        h = equipment.holdings(nodes)["char-t"]
        item = equipment.Item
        pouch = item("POUCH", "pouch-t")
        self.assertEqual(h.worn, {"Ring2": item("RING_A", "ring-t")})
        self.assertEqual(dict(h.carried), {item("SWORD", "sword-t"): 1, pouch: 1,
                                           item("POTION", "potion-t", inside=(pouch,)): 1,
                                           item("RING_B", "ring-t", story=True): 1})

    def test_no_snapshot_is_an_error(self):
        with self.assertRaises(ValueError):
            equipment.holdings([_item("a", "B")])
        with self.assertRaises(ValueError):
            lsmf.Blob(b"XXXX" + bytes(100))


if __name__ == "__main__":
    unittest.main()
