"""Against the real game install; skipped when the game isn't found."""
import unittest

from tests import helpers


@unittest.skipUnless(helpers.game_available(), "game data not found")
class GameData(unittest.TestCase):
    def test_text(self):
        from bg3lib.game import text
        self.assertTrue(any("definitely sick" in t for _h, t in text.search("You're definitely sick.")))

    def test_stats_inheritance_and_description(self):
        from bg3lib.game import stats, templates
        self.assertEqual(stats.chain("Target_TAD_BlackHole")[1], "Target_TADPOLE")
        self.assertIn("gravity", stats.description("Target_TAD_BlackHole"))
        self.assertEqual(templates.display_name("MAG_TheThorns_Trident"), "Nyrulna")
        self.assertIn("Versatile", stats.field("MAG_TheThorns_Trident", "Weapon Properties"))  # names with spaces

    def test_origins_and_approval(self):
        from bg3lib.game import approvals, origins
        for name in ("Laezel", "Karlach", "Shadowheart", "Minthara"):  # Karlach lives only in the base layer
            self.assertIn(name, origins.origins().by_uuid.values())
        self.assertIn("Astarion", origins.origins().by_template.values())
        self.assertIsNone(approvals.describe("00000000-0000-0000-0000-000000000000"))
        self.assertIn("not in the game data", approvals.describe("deadbeef-0000-0000-0000-000000000000"))

    def test_progression(self):
        from bg3lib.game import progression
        sorc = progression.find_class("Sorcerer")
        self.assertEqual({s.display for s in progression.subclasses(sorc.name)},
                         {"Draconic Bloodline", "Wild Magic", "Storm Sorcery", "Shadow Magic"})
        # Patch 8 subclasses live in GustavX.pak: losing that file drops them silently.
        self.assertEqual(progression.find_class("Death Domain").parent, "Cleric")
        lvl2, = [s for s in progression.steps_for(sorc) if s.level == 2]
        self.assertIn(("SelectPassives", ["49704931-e47b-4ce6-abc6-dfa7ba640752", "2", "Metamagic"]), lvl2.selectors)
        first = [s for s in progression.steps_for(sorc, multiclass=True) if s.level == 1]
        self.assertTrue(first and first[0].multiclass)
        self.assertEqual(progression.find_class("storm sorcery").parent, "Sorcerer")

    def test_feats(self):
        from bg3lib.game import feats
        gwm, = [f for f in feats.feats() if f.name == "GreatWeaponMaster"]
        self.assertIn("GreatWeaponMaster_BonusDamage", gwm.passives)
        self.assertTrue(any(f.requirements for f in feats.feats()))

    def test_items_sharing_stats_keep_their_own_names(self):
        from bg3lib.game import templates
        name = templates.item_name("51c2ee09-25e3-4872-ab84-e4d6e4af1246", "ARM_ChainShirt_Body_Shar")
        self.assertEqual(name, "Damaged Dark Justiciar Armour")
        self.assertEqual(templates.item_name("no-such-template", "MAG_TheThorns_Trident"), "Nyrulna")

    def test_trader_pool(self):
        from bg3lib.game import traders
        t, = traders.find("Exxvikyap")
        self.assertIn("MAG_Stalker_Gloves", [i for table in t.tables for i in traders.pool(table)])


if __name__ == "__main__":
    unittest.main()
