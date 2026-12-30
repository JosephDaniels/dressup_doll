import json
import os
import unittest
import tempfile

from model import Clothing, Wardrobe, Damage


class TestRepair(unittest.TestCase):

    def _worn_shirt(self):
        c = Clothing()
        c.name = "shirt"
        c.max_durability = 100
        c.current_durability = 60
        c.rip(location="left_elbow", size=20)
        c.set_bloody(location="torso", source="Bob", severity=70)
        return c

    def test_full_repair_restores_durability_and_damages(self):
        c = self._worn_shirt()
        c.repair()
        self.assertEqual(c.current_durability, 100)
        self.assertEqual(c.damages, [])
        self.assertFalse(c.is_ripped)

    def test_full_repair_does_not_clean(self):
        c = self._worn_shirt()
        c.repair()
        self.assertTrue(c.is_bloody)   # stains persist

    def test_partial_repair_restores_durability(self):
        c = self._worn_shirt()
        c.repair(amount=10)
        self.assertEqual(c.current_durability, 70)

    def test_partial_repair_removes_one_damage(self):
        c = self._worn_shirt()
        c.repair(amount=25)
        self.assertEqual(c.damages, [])
        self.assertEqual(c.current_durability, 85)

    def test_partial_repair_skips_too_big_damage(self):
        c = self._worn_shirt()
        c.rip(location="right_knee", size=80)
        c.repair(amount=10)   # neither 20 nor 80 fits
        self.assertEqual(len(c.damages), 2)

    def test_repair_specific_damage(self):
        c = self._worn_shirt()
        d = c.rip(location="right_knee", size=30)
        c.repair(damage=d)
        self.assertNotIn(d, c.damages)
        self.assertEqual(c.current_durability, 90)

    def test_repair_capped_at_max(self):
        c = Clothing()
        c.max_durability = 100
        c.current_durability = 90
        c.repair(amount=50)
        self.assertEqual(c.current_durability, 100)


class TestColours(unittest.TestCase):

    def test_primary_colour(self):
        c = Clothing()
        c.set_colour("red")
        self.assertEqual(c.primary_colour, "red")

    def test_secondary_colour(self):
        c = Clothing()
        c.set_colour("red", "primary")
        c.set_colour("white", "trim")
        self.assertEqual(c.colours["primary"], "red")
        self.assertEqual(c.colours["trim"], "white")
        self.assertEqual(c.primary_colour, "red")

    def test_no_colour(self):
        c = Clothing()
        self.assertEqual(c.primary_colour, "")

    def test_colour_survives_stains(self):
        # a red shirt that got bloody is still a red shirt
        c = Clothing()
        c.set_colour("red")
        c.set_bloody(location="torso", source="Bob", severity=70)
        self.assertEqual(c.primary_colour, "red")
        self.assertTrue(c.is_bloody)


class TestSerialization(unittest.TestCase):

    def _full_garment(self):
        c = Clothing()
        c.name = "hoodie"
        c.description = "A cozy hoodie"
        c.material = "80% cotton"
        c.set_colour("grey", "primary")
        c.set_colour("red", "trim")
        c.set_layer("outer")
        c.max_durability = 100
        c.current_durability = 70
        c.add_wear_mode("hood_down", ["torso", "arms"])
        c.add_wear_mode("hood_up", ["torso", "arms", "top_of_head"])
        c.rip(location="left_elbow", size=20)
        c.set_bloody(location="right_sleeve", source="Bob", severity=60)
        c.set_smelly("smoke", source="", severity=40)
        c.set_sweaty(source="Bob", severity=20)
        return c

    def test_round_trip_basic(self):
        c = self._full_garment()
        data = c.to_dict()
        c2 = Clothing.from_dict(data)
        self.assertEqual(c2.name, "hoodie")
        self.assertEqual(c2.description, "A cozy hoodie")
        self.assertEqual(c2.material, "80% cotton")
        self.assertEqual(c2.colours, {"primary": "grey", "trim": "red"})
        self.assertEqual(c2.layer, "outer")
        self.assertEqual(c2.max_durability, 100)
        self.assertEqual(c2.current_durability, 70)

    def test_round_trip_wear_modes(self):
        c = self._full_garment()
        c.set_wear_mode("hood_up")
        c2 = Clothing.from_dict(c.to_dict())
        self.assertEqual([m.name for m in c2.wear_modes],
                         ["hood_down", "hood_up"])
        self.assertEqual(c2.current_mode.name, "hood_up")
        self.assertEqual(c2.is_worn_on_your,
                         c.is_worn_on_your)

    def test_round_trip_damages_stains_smells(self):
        c = self._full_garment()
        c2 = Clothing.from_dict(c.to_dict())
        self.assertEqual(len(c2.damages), 1)
        self.assertEqual(c2.damages[0].location, "left_elbow")
        self.assertEqual(len(c2.stains), 1)
        self.assertEqual(c2.stains[0].source, "Bob")
        self.assertEqual(c2.stains[0].severity, 60)
        self.assertEqual(len(c2.smells), 2)

    def test_round_trip_via_json(self):
        c = self._full_garment()
        text = json.dumps(c.to_dict())
        c2 = Clothing.from_dict(json.loads(text))
        self.assertEqual(c2.name, "hoodie")
        self.assertTrue(c2.is_bloody)
        self.assertTrue(c2.is_smelly)

    def test_wardrobe_save_load(self):
        w = Wardrobe()
        shirt = Clothing()
        shirt.name = "shirt"
        shirt.set_layer("base")
        shirt.add_wear_mode("default", ["torso", "arms"])
        shirt.max_durability = 100
        shirt.current_durability = 100
        w.wear(shirt)

        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            w.save(path)
            w2 = Wardrobe.load(path)
            self.assertEqual(len(w2.worn), 1)
            self.assertEqual(w2.worn[0].name, "shirt")
            self.assertEqual(w2.worn[0].is_worn_on_your,
                             ["torso", "left_arm", "right_arm",
                              "left_forearm", "right_forearm"])
        finally:
            os.remove(path)

    def test_unknown_layer_on_load_raises(self):
        data = {"name": "shirt", "layer": "nonexistent"}
        with self.assertRaises(ValueError):
            Clothing.from_dict(data)

class TestWearModes(unittest.TestCase):

    def test_wear_and_change_by_mode_name(self):
        hoodie = Clothing()
        hoodie.max_durability = hoodie.current_durability = 10
        hoodie.add_wear_mode("down", ["torso"])
        hoodie.add_wear_mode("up", ["torso", "top_of_head"])
        w = Wardrobe()
        self.assertTrue(w.wear(hoodie, mode="down"))
        self.assertTrue(w.change_mode(hoodie, "up"))
        self.assertIn("top_of_head", hoodie.is_worn_on_your)
        with self.assertRaises(ValueError):
            w.change_mode(hoodie, "sideways")
