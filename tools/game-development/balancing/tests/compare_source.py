"""Reference comparisons using only known, pinned source files and synthetic inputs."""
from __future__ import annotations

import argparse
import ast
import contextlib
import copy
from dataclasses import asdict
from enum import Enum
import importlib.util
import io
import json
import math
from pathlib import Path
import statistics
import sys
import tempfile
from collections import defaultdict
from types import SimpleNamespace
from typing import Dict, Any

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from card_audit import audit_decks,audit_budgets,card_value
from session_summary import summarise_played_sessions
import idle_economy


def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


def load_definition(path,name,namespace):
    """Run one inspected pure definition; do not import the source game engine."""
    parsed=ast.parse(path.read_text(encoding="utf-8"))
    definitions=[node for node in parsed.body if isinstance(node,(ast.ClassDef,ast.FunctionDef))
                 and node.name==name]
    assert len(definitions)==1, name
    module=ast.Module(body=definitions,type_ignores=[])
    exec(compile(module,str(path),"exec"),namespace)
    return namespace[name]


def compare_moonrail(path):
    m=load_module(path,"reference_moonrail")
    cards=[
        {"id":"a","name":"A","attack":1,"health":2,"lumen":1,"rarity":"common","sigils":["airborne"]},
        {"id":"b","name":"B","attack":2,"health":1,"blood":1,"rarity":"common","sigils":["unknown"]},
        {"id":"c","name":"C","attack":6,"health":2,"bones":2,"rarity":"common","sigils":["reach"]},
        {"id":"d","name":"D","attack":0,"health":1,"lumen":0,"rarity":"common","role":"wound","sigils":[]},
        {"id":"e","name":"E","attack":1,"health":3,"lumen":2,"rarity":"legendary","sigils":[]},
    ]
    pools={"Alpha":["a","b","a"],"Beta":["c","d","b","e"]}
    profile={"stat_weights":{"attack":1.55,"health":.72},"modifier_field":"sigils",
             "modifier_weights":dict(m.SIGIL_VALUE),"unknown_modifier_weight":0,
             "spread_limit":.75,"outlier_threshold":1.8,"min_bucket_size":3,"excluded_roles":["wound"]}
    normalized=[dict(card,cost=m.lumen_cost(card)) for card in cards]
    for old,new in zip(cards,normalized):
        assert card_value(new,profile)==m.card_value(old)
    result=audit_decks(normalized,pools,profile)
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        m.CARD_PATH=root/"cards.json"
        m.ENGINE_PATH=root/"ritual.js"
        m.CARD_PATH.write_text(json.dumps(cards),encoding="utf-8")
        m.ENGINE_PATH.write_text("const STARTER_POOLS = {Alpha: ['a','b','a'], Beta: ['c','d','b','e']\n  };",
                                 encoding="utf-8")
        stdout=io.StringIO()
        with contextlib.redirect_stdout(stdout):
            assert m.main()==0
        lines=stdout.getvalue()
    for deck in result["decks"]:
        curve="/".join(f"{cost}:{count}" for cost,count in deck["cost_curve"].items())
        expected=(f"- {deck['name']:11} efficacité {deck['mean_efficiency']:4.2f} · "
                  f"valeur {deck['mean_value']:4.2f} · coût {deck['mean_cost']:3.2f} · courbe {curve}")
        assert expected in lines,expected
    assert f"Écart d'efficacité entre decks : {result['efficiency_spread']:.2f}" in lines
    expected=[f"- {row['name']} · ✦{row['cost']} · écart {row['deviation']:+.2f}" for row in result["outliers"]]
    actual=[line for line in lines.splitlines() if " · ✦" in line]
    assert expected==actual,(expected,actual)
    assert ("GARDE-FOU : OK" in lines)==result["within_spread_limit"]
    print(f"Moonrail parity: {len(cards)} card values, {len(pools)} deck summaries, spread and outliers.")


def compare_chess(path):
    original=load_definition(path,"summarise_played_sessions",{"defaultdict":defaultdict,"math":math})
    profile={"history_key":"campaign_balance_history","group_fields":{
        "stage":[1,2,3,4,5,6],"route":["steady","safe","risk"],"ai_difficulty":["easy","normal","hard"]},
        "result_field":"result","victory":"victory","defeat":"defeat"}
    rows=[]
    for stage in range(1,7):
        for route in ("steady","safe","risk"):
            for level in ("easy","normal","hard"):
                rows.append(dict(stage=stage,route=route,ai_difficulty=level,result="victory"))
                if stage%2:
                    rows.append(dict(stage=stage,route=route,ai_difficulty=level,result="defeat"))
    rows.extend([None,{},{"stage":True,"route":"safe","ai_difficulty":"easy","result":"victory"},
                 {"stage":1,"route":"safe","ai_difficulty":"easy","result":"abandon"}])
    meta={"campaign_balance_history":rows}
    expected=original(meta)
    assert expected==summarise_played_sessions(meta,profile)
    assert original({})==summarise_played_sessions({},profile)
    print(f"Chess parity: {len(expected)} grouped reports, including Wilson intervals, and empty history.")


def compare_bestiary(path):
    # The source simulator imports game/UI/scientific dependencies and has an unresolved
    # Any annotation; only the inspected pure formula class is evaluated with neutral types.
    Rarity=Enum("Rarity","COMMON UNCOMMON RARE EPIC LEGENDARY OTHER")
    Keyword=Enum("Keyword","TIRAILLEUR GARDE VOL PERCEE BOND CARAPACE ETHEREE OTHER")
    StatusEffect=Enum("StatusEffect","VENIN BRULURE SAIGNEMENT FRACTURE MALEDICTION EROSION OTHER")
    original=load_definition(path,"BalanceFormulas",
                             {"Rarity":Rarity,"Keyword":Keyword,"StatusEffect":StatusEffect,
                              "Card":SimpleNamespace,"Dict":Dict,"Any":Any})
    profile={"stat_weights":{"attack":1.0,"health":.8,"speed":.5},"stat_offsets":{"speed":-1},
             "modifier_field":"keywords","modifier_weights":{
                 "TIRAILLEUR":.5,"GARDE":.5,"VOL":.5,"PERCEE":1.0,"BOND":1.0,"CARAPACE":1.0,"ETHEREE":1.0},
             "unknown_modifier_weight":.5,"cost_penalty":.5,
             "budgets":{"COMMON":5,"UNCOMMON":7,"RARE":9,"EPIC":11,"LEGENDARY":13},
             "default_budget":5,"tolerance":1.0}
    count=0
    for rarity in Rarity:
        for index,keywords in enumerate(([],[Keyword.GARDE],[Keyword.BOND,Keyword.OTHER])):
            obj=SimpleNamespace(base_atk=2+index,base_dur=3+index,base_spd=1+index,
                                keywords=keywords,cost=index+1,rarity=rarity)
            normalized={"id":"neutral","attack":obj.base_atk,"health":obj.base_dur,
                        "speed":obj.base_spd,"cost":obj.cost,"rarity":rarity.name,
                        "keywords":[k.name for k in keywords]}
            new=audit_budgets([normalized],profile)["cards"][0]
            old=original.validate_card(obj)
            for key in ("valid","budget","recommendation"):
                assert new[key]==old[key],(key,new,old)
            for key in ("actual","difference"):
                assert math.isclose(new[key],old[key],rel_tol=0,abs_tol=1e-12),(key,new,old)
            count+=1
    print(f"Bestiary parity: {count} isolated theoretical card budget cases; engine not executed.")


def compare_idle(path):
    old=load_module(path,"reference_idle_economy")
    count=0
    for base,growth,owned in ((10,1.15,0),(10,1.15,2),(3,1,7),(10,.9,1),(10,2,-1)):
        assert old.cost_of_next(base,growth,owned)==idle_economy.cost_of_next(base,growth,owned)
        count+=1
    for gold,cps in ((0,0),(20,2),(100,4),(1,0)):
        args=([("a",10,1.15,1),("b",50,1.2,6)],{"a":1},gold,cps)
        prior=old.recommend_purchase(*args)
        current=idle_economy.recommend_purchase(*args)
        assert asdict(prior)==asdict(current)
        assert old.describe_advice(prior)==idle_economy.describe_advice(current)
        count+=1
    for args in ((10,1.15,0,100,100),(1,1,0,100,3),(10,1.2,3,0,10),(10,1.15,2,200,100)):
        assert asdict(old.plan_bulk_purchase(*args))==asdict(idle_economy.plan_bulk_purchase(*args))
        count+=1
    print(f"Idle Clicker parity: {count} exact library cases (cost, recommendation, batch).")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("moonrail","chess","bestiary","prototypes"):
        parser.add_argument("--"+name+"-root",type=Path,required=True)
    args=parser.parse_args()
    compare_moonrail(args.moonrail_root/"tools/balance_ritual.py")
    compare_chess(args.chess_root/"tools/campaign_balance.py")
    compare_bestiary(args.bestiary_root/"core/balance.py")
    compare_idle(args.prototypes_root/"idle-clicker/idle_economy.py")


if __name__=="__main__":
    main()
