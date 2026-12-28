"""Exact dice math: hand-checked odds."""
import unittest
from fractions import Fraction as F

from tests import helpers  # noqa: F401  (sets the import path)
from bg3lib.rules import dice


class Dice(unittest.TestCase):
    def test_parse_and_mean(self):
        d = dice.Damage.parse("2d6+5")
        self.assertEqual(d.mean(), 12)
        self.assertEqual(d.mean(crit=True), 19)  # crits double dice, not the flat bonus
        self.assertEqual(dice.Damage.parse("1d8-1+1d4").mean(), F(9, 2) - 1 + F(5, 2))
        with self.assertRaises(ValueError):
            dice.Damage.parse("2d6+x")

    def test_natural_20_and_1(self):
        never = dice.attack(0, 30, dice.Damage.parse("1"))
        self.assertEqual((never.hit, never.crit), (F(1, 20), F(1, 20)))
        always = dice.attack(20, 2, dice.Damage.parse("1"))
        self.assertEqual(always.hit, F(19, 20))

    def test_advantage_and_bonus_dice(self):
        self.assertEqual(dice.attack(0, 11, dice.Damage.parse("1")).hit, F(1, 2))
        self.assertEqual(dice.attack(0, 11, dice.Damage.parse("1"), advantage=1).hit, F(3, 4))
        self.assertEqual(dice.attack(0, 11, dice.Damage.parse("1"), advantage=-1).hit, F(1, 4))
        self.assertEqual(dice.attack(6, 17, dice.Damage.parse("1"), roll_bonus=[(1, 4)]).hit, F(5, 8))

    def test_improved_critical(self):
        self.assertEqual(dice.attack(0, 30, dice.Damage.parse("1"), crit_on=19).crit, F(1, 10))

    def test_saves_have_no_automatic_results(self):
        self.assertEqual(dice.save_fails(18, 3), F(7, 10))
        self.assertEqual(dice.save_fails(30, 0), 1)   # a natural 20 doesn't save
        self.assertEqual(dice.save_fails(1, 0), 0)    # a natural 1 doesn't fail


if __name__ == "__main__":
    unittest.main()
