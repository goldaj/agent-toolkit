"""Synthetic fixtures, standalone standard library tests."""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from common import read_json
from card_audit import audit_decks, audit_budgets, card_value
from session_summary import summarise_played_sessions
from idle_economy import cost_of_next,recommend_purchase,plan_bulk_purchase,format_duration,describe_advice


class CardsTests(unittest.TestCase):
    def setUp(self):
        self.deck=read_json(HERE/"examples/deck.json")
        self.budget=read_json(HERE/"examples/budget.json")

    def test_deck_value_and_curve(self):
        d=self.deck
        result=audit_decks(d["cards"],d["pools"],d["profile"])
        self.assertEqual(result["card_count"],4)
        self.assertEqual(result["decks"][0]["cost_curve"],{1:3})
        self.assertEqual(result["decks"][1]["cost_curve"],{0:1,1:2})
        self.assertAlmostEqual(result["decks"][0]["mean_value"],(3.49+3.82+3.49)/3)
        self.assertTrue(any(row["id"]=="c" for row in result["outliers"]))
        self.assertFalse(any(row["id"]=="d" for row in result["outliers"]))

    def test_zero_cost_floor_and_repeated_cards(self):
        d=self.deck
        r=audit_decks(d["cards"],{"one":["d","d"]},d["profile"])
        self.assertAlmostEqual(r["decks"][0]["mean_efficiency"],.72)
        self.assertEqual(r["decks"][0]["cost_curve"],{0:2})
        self.assertTrue(r["within_spread_limit"])

    def test_missing_and_duplicate_cards(self):
        d=self.deck
        for pool in (["missing"],[]):
            with self.assertRaises(ValueError):
                audit_decks(d["cards"],{"bad":pool},d["profile"])
        with self.assertRaises(ValueError):
            audit_decks(d["cards"]+[d["cards"][0]],d["pools"],d["profile"])

    def test_unknown_modifier_default_and_no_mutation(self):
        d=self.deck
        card=copy.deepcopy(d["cards"][0])
        card["sigils"].append("unknown")
        original=copy.deepcopy(card)
        self.assertAlmostEqual(card_value(card,d["profile"]),3.49)
        self.assertEqual(card,original)

    def test_invalid_cost_weights_and_thresholds(self):
        d=self.deck
        for modified in ({"cost":-1},{"cost":True},{"attack":float("inf")}):
            cards=copy.deepcopy(d["cards"])
            cards[0].update(modified)
            with self.assertRaises(ValueError):
                audit_decks(cards,d["pools"],d["profile"])
        profile=dict(d["profile"],min_bucket_size=0)
        with self.assertRaises(ValueError):
            audit_decks(d["cards"],d["pools"],profile)

    def test_budget_offset_modifier_and_tolerance(self):
        b=self.budget
        result=audit_budgets(b["cards"],b["profile"])
        a=result["cards"][0]
        self.assertAlmostEqual(a["actual"],4.4)
        self.assertTrue(a["valid"])
        self.assertEqual(a["recommendation"],"Carte équilibrée")
        self.assertFalse(result["cards"][1]["valid"])

    def test_budget_unknown_rarity_and_keyword(self):
        b=self.budget
        card=dict(b["cards"][0],rarity="unknown",keywords=["unknown"])
        row=audit_budgets([card],b["profile"])["cards"][0]
        self.assertEqual(row["budget"],5)
        self.assertAlmostEqual(row["actual"],4.4)

    def test_cli_deck_and_budget(self):
        for mode,path in (("decks","deck.json"),("budgets","budget.json")):
            r=subprocess.run([sys.executable,str(HERE/"card_audit.py"),mode,str(HERE/"examples"/path)],
                             text=True,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertIn("NOT_a_playtest",json.loads(r.stdout)["kind"])


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.history=read_json(HERE/"examples/history.json")
        self.profile=read_json(HERE/"examples/history-profile.json")

    def test_group_aggregation_and_wilson(self):
        rows=summarise_played_sessions(self.history,self.profile)
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]["area"],1)
        self.assertEqual(rows[0]["observed_encounters"],2)
        self.assertEqual(rows[0]["victories"],1)
        self.assertEqual(rows[0]["observed_win_rate"],.5)
        self.assertAlmostEqual(rows[0]["wilson95_low"],.0945,places=4)
        self.assertAlmostEqual(rows[0]["wilson95_high"],.9055,places=4)

    def test_invalid_rows_and_bool_not_number(self):
        history={"encounters":[None,{},{"area":True,"route":"a","result":"win"},
                               {"area":1,"route":"a","result":"abandon"}]}
        self.assertEqual(summarise_played_sessions(history,self.profile),[])

    def test_empty_and_bad_history(self):
        self.assertEqual(summarise_played_sessions({},self.profile),[])
        with self.assertRaises(ValueError):
            summarise_played_sessions({"encounters":{}},self.profile)

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            summarise_played_sessions(self.history,dict(self.profile,group_fields={"area":[1,"two"]}))
        with self.assertRaises(ValueError):
            summarise_played_sessions(self.history,dict(self.profile,victory="loss"))

    def test_cli_no_output_file(self):
        r=subprocess.run([sys.executable,str(HERE/"session_summary.py"),str(HERE/"examples/history.json"),
                          str(HERE/"examples/history-profile.json")],text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(len(json.loads(r.stdout)),2)


class IdleTests(unittest.TestCase):
    def test_cost_rounding_and_invalid(self):
        self.assertEqual(cost_of_next(10,1.15,2),13)
        self.assertTrue(math.isinf(cost_of_next(10,.9,1)))
        self.assertTrue(math.isinf(cost_of_next(10,2,-1)))

    def test_advice_and_zero_cps(self):
        options=[("a",10,1.15,1),("b",50,1.2,6)]
        result=recommend_purchase(options,{"a":1},20,2)
        self.assertEqual(result.name,"b")
        self.assertEqual(result.seconds_until_affordable,15)
        self.assertAlmostEqual(result.payback_seconds,50/6)
        self.assertIsNone(recommend_purchase(options,{},0,0).seconds_until_affordable)
        self.assertIsNone(recommend_purchase([],{},10,1))
        self.assertIn("amortissement",describe_advice(result))

    def test_bulk_matches_individual_and_cap(self):
        result=plan_bulk_purchase(10,1.15,0,100)
        self.assertEqual(result.spent,sum(cost_of_next(10,1.15,i) for i in range(result.quantity)))
        self.assertEqual(result.remaining_gold,100-result.spent)
        capped=plan_bulk_purchase(1,1,0,100,3)
        self.assertEqual((capped.quantity,capped.spent,capped.capped),(3,3,True))

    def test_commands(self):
        for action,path in (("recommend","idle-recommend.json"),("bulk","idle-bulk.json")):
            r=subprocess.run([sys.executable,str(HERE/"idle_economy.py"),action,str(HERE/"examples"/path)],
                             text=True,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertIsInstance(json.loads(r.stdout),dict)

    def test_duration(self):
        self.assertEqual(format_duration(120),"2 min")
        self.assertEqual(format_duration(float("inf")),"inconnu")


if __name__=="__main__":
    unittest.main()
