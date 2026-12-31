"""Tests for the art files and dressing rules, run without a window."""

import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

from game import assets, config
from game.outfit import Outfit


class GameTest(unittest.TestCase):

    def setUp(self):
        pygame.display.init()
        pygame.display.set_mode((1, 1))
        self.body = assets.load_body(config.ASSET_DIR)
        items, self.errors = assets.load_closet(config.ASSET_DIR,
                                                self.body.image.get_size())
        self.outfit = Outfit(items, self.body.slots)
        self.by_id = {i.clothing.item_id: i for i in items}

    def test_every_item_loads(self):
        self.assertEqual(self.errors, [])

    def test_every_image_has_something_in_it(self):
        for item in self.outfit.items:
            for mode, image in item.images.items():
                with self.subTest(item=item.clothing.item_id, mode=mode):
                    self.assertGreater(image.get_bounding_rect().w, 0)

    def test_every_slot_used_by_clothing_has_a_hit_area(self):
        for item in self.outfit.items:
            for mode in item.clothing.wear_modes:
                self.assertEqual(set(mode.slots) - set(self.body.slots), set())

    def test_every_item_can_be_worn_and_removed(self):
        for item in self.outfit.items:
            for mode in item.clothing.wear_modes:
                self.assertTrue(self.outfit.put_on(item, mode.name)[0])
                self.assertTrue(self.outfit.take_off(item)[0])

    def test_same_layer_conflicts_and_other_layers_stack(self):
        self.assertTrue(self.outfit.put_on(self.by_id["white_tshirt"])[0])
        self.assertFalse(self.outfit.put_on(self.by_id["red_tshirt"])[0])
        self.assertFalse(self.outfit.put_on(self.by_id["dress"])[0])
        self.assertTrue(self.outfit.put_on(self.by_id["blue_sweater"])[0])

    def test_a_full_everyday_outfit_fits(self):
        for name, mode in (("briefs", None), ("white_tshirt", None),
                           ("white_sock", "left"), ("striped_sock", "right"),
                           ("blue_jeans", None), ("sneakers", None),
                           ("red_cap", None)):
            worked, message = self.outfit.put_on(self.by_id[name], mode)
            self.assertTrue(worked, message)

    def test_draw_order_is_inner_first(self):
        for name in ("grey_hoodie", "tank_top", "white_tshirt"):
            self.outfit.put_on(self.by_id[name])
        self.assertEqual([i.clothing.item_id for i in self.outfit.worn_items()],
                         ["tank_top", "white_tshirt", "grey_hoodie"])

    def test_legs_and_arms_can_be_worn_one_side_or_both(self):
        for kind in ("stocking", "sleeve"):
            left, right = self.by_id[kind + "_left"], self.by_id[kind + "_right"]
            self.assertTrue(self.outfit.put_on(left)[0])
            self.assertTrue(self.outfit.put_on(right)[0])
            self.outfit.take_off(left)
            self.assertTrue(self.outfit.is_worn(right))

    def test_stockings_go_under_jeans_and_replace_fishnets(self):
        self.assertTrue(self.outfit.put_on(self.by_id["stocking_left"])[0])
        self.assertFalse(self.outfit.put_on(self.by_id["fishnet_left"])[0])
        self.assertTrue(self.outfit.put_on(self.by_id["blue_jeans"])[0])

    def test_one_hairstyle_at_a_time(self):
        self.assertTrue(self.outfit.put_on(self.by_id["hair_bob"])[0])
        self.assertFalse(self.outfit.put_on(self.by_id["hair_bun"])[0])

    def test_backgrounds_load(self):
        scenes = assets.load_backgrounds(config.ASSET_DIR, (1100, 760))
        self.assertGreaterEqual(len(scenes), 5)

    def test_sock_goes_on_the_foot_it_is_dropped_on(self):
        sock = self.by_id["white_sock"]
        for side in ("left", "right"):
            pos = self.body.slots[side + "_foot"].center
            self.assertEqual(self.outfit.mode_for_drop(sock, pos), side)

    def test_hood_up_blocked_by_nothing_in_other_layer(self):
        self.outfit.put_on(self.by_id["red_cap"])
        hoodie = self.by_id["grey_hoodie"]
        self.outfit.put_on(hoodie)
        self.assertTrue(self.outfit.cycle_mode(hoodie)[0])
        self.assertEqual(hoodie.clothing.current_mode.name, "hood_up")

    def test_ripped_item_cannot_be_put_on(self):
        shirt = self.by_id["red_tshirt"]
        shirt.clothing.rip("torso", 30)
        self.assertFalse(self.outfit.put_on(shirt)[0])
        shirt.clothing.repair()
        self.assertTrue(self.outfit.put_on(shirt)[0])

    def test_save_and_load(self):
        shirt = self.by_id["red_tshirt"]
        self.outfit.put_on(shirt)
        shirt.clothing.set_bloody("torso", severity=50)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "o.json")
            self.outfit.save(path)
            self.outfit.take_off(shirt)
            shirt.clothing.clean()
            self.outfit.load(path)
        self.assertTrue(self.outfit.is_worn(shirt))
        self.assertTrue(shirt.clothing.is_bloody)

    def test_bad_save_file_leaves_outfit_alone(self):
        self.outfit.put_on(self.by_id["red_cap"])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "o.json")
            with open(path, "w") as f:
                f.write("{broken")
            with self.assertRaises(ValueError):
                self.outfit.load(path)
        self.assertTrue(self.outfit.is_worn(self.by_id["red_cap"]))

    def test_broken_item_file_is_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            os.mkdir(os.path.join(folder, "clothing"))
            with open(os.path.join(folder, "clothing", "bad.json"), "w") as f:
                f.write("{")
            items, errors = assets.load_closet(folder, (500, 720))
        self.assertEqual(items, [])
        self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
