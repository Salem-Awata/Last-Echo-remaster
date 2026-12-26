import json
import unittest
from unittest.mock import Mock, patch

import pygame as pg

import last_echo_game as game
from last_echo.steel_art import SteelArt, ROOT


class SteelCards(unittest.TestCase):
    def test_denial_overrides_lock_then_restores_it(self):
        state = game.shop_card_state
        self.assertEqual(state(False,False,False,False),"idle")
        self.assertEqual(state(False,False,True,False),"hover")
        self.assertEqual(state(False,True,True,True),"denied")
        self.assertEqual(state(False,True,True,False),"locked")
        self.assertEqual(state(True,True,True,False),"sold")

    def test_live_shop(self):
        g = game.Game(42,1)
        g.state = "shop"
        g.shop_options = ["Edge","Guard","Phoenix"]
        g.player.health -= 30
        g.rewards.coins = 0
        with (patch.object(game,"steel",Mock(fonts={1:Mock()})), patch.object(game,"screen",Mock()),
              patch.object(game,"label"), patch.object(game,"small_font",Mock()),
              patch.object(game,"font",Mock()), patch.object(game,"pointer",return_value=(320,154)),
              patch.object(pg.time,"get_ticks",return_value=1000) as ticks):
            def cards():
                game.steel.card.reset_mock()
                game.draw_shop(g)
                return [call.args[1:] for call in game.steel.card.call_args_list]

            initial = cards()
            self.assertEqual([row[2] for row in initial],["common","rare","legendary",None,None])
            # Nothing is affordable at zero coins, so hover must not show either.
            self.assertEqual([row[1] for row in initial],["locked"]*5)
            game.purchase(g,4,Mock())
            ticks.return_value = 1040
            denied = cards()[4]
            self.assertEqual(denied[1],"denied")
            self.assertNotEqual(denied[0].x,initial[4][0].x)
            ticks.return_value = 1250
            self.assertEqual(cards()[4],initial[4])
            game.purchase(g,1,Mock())
            self.assertFalse(g.shop_bought)
            g.rewards.coins = 1000
            ticks.return_value = 1500
            self.assertEqual([row[1] for row in cards()],["idle","hover","idle","idle","idle"])
            price = g.shop_price(1)
            game.purchase(g,1,Mock())
            self.assertEqual(g.rewards.coins,1000-price)
            self.assertEqual([row[1] for row in cards()[:3]],["locked","sold","locked"])

    def test_repair_charges_the_shown_price(self):
        for flag in (None,Mock()):
            for wave in (1,10,20):
                with self.subTest(steel=bool(flag),wave=wave), patch.object(game,"steel",flag):
                    g = game.Game(42,wave)
                    g.state = "shop"
                    g.player.health = 50
                    price = g.shop_price(3)
                    g.rewards.coins = price-1
                    game.purchase(g,3,Mock())
                    self.assertEqual((g.rewards.coins,g.player.health),(price-1,50))
                    g.rewards.coins = price
                    game.purchase(g,3,Mock())
                    self.assertEqual((g.rewards.coins,g.player.health),(0,80))
                    self.assertEqual(price,{1:15,10:26,20:38}[wave] if flag else 15)

    def test_trim_caps_survive_both_sizes(self):
        art = SteelArt.__new__(SteelArt)
        art.entries = json.loads((ROOT/"manifest.json").read_bytes())["assets"]
        art.cells = {}
        key = "ui/rarity_trim"
        sheet = pg.image.load(str(ROOT/art.entries[key]["path"]))
        for i in range(3):
            art.cells[key,1,0,i] = sheet.subsurface(i*24,0,24,24)
            for size in ((170,95),(257,61)):
                overlay = art.nine(key,size,i)
                self.assertEqual(overlay.get_bounding_rect(),pg.Rect(size[0]-5-3*i,4,2+3*i,7))
