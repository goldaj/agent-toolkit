import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from turn_metrics import TurnMetrics

class Clock:
    def __init__(self): self.t=0
    def __call__(self): return self.t

class TurnTests(unittest.TestCase):
    def test_stage_mark_first_and_duration(self):
        clock=Clock(); m=TurnMetrics(clock=clock)
        m.begin(1,"local","audio",0)
        clock.t=.1; m.mark(1,"llm_start")
        clock.t=.3; m.mark(1,"llm_end")
        clock.t=.4; m.mark(1,"llm_end")
        m.duration(1,"stt_duration",7.25)
        m.add_tokens(1,input_tokens=20,output_tokens=2)
        m.add_tokens(1,input_tokens=10,output_tokens=4)
        clock.t=.5; m.end(1)
        s=m.summary()[0]
        self.assertEqual(s["latency"]["llm_end"]["p50_ms"],300)
        self.assertEqual(s["latency"]["llm_duration_ms"]["p95_ms"],200)
        self.assertEqual(s["latency"]["total_ms"]["p95_ms"],500)
        self.assertEqual(s["latency"]["stt_duration"]["p50_ms"],7.2)
        self.assertEqual(s["usage"],{"n":1,"input_tokens":30,"output_tokens":6})
        self.assertIsNone(s["cost_usd"]); self.assertIsNone(s["first_audible_ms"])
    def test_ring_groups_percentiles_missing_usage(self):
        c=Clock(); m=TurnMetrics(clock=c,max_samples=2)
        for turn, ms in enumerate((5,10,30)):
            m.begin(turn,"local","text",c.t)
            c.t+=ms/1000; m.end(turn)
        m.begin(5,"local","audio",c.t); c.t+=.05; m.end(5,"cancelled")
        a,t=m.summary()
        self.assertEqual(a["failed"],1)
        self.assertEqual(t["samples"],2)
        self.assertEqual(t["latency"]["total_ms"]["p50_ms"],20)
        self.assertEqual(t["latency"]["total_ms"]["p95_ms"],29)
        self.assertEqual(t["usage"],{"n":0,"input_tokens":0,"output_tokens":0})
        self.assertEqual(m.pending,{})
    def test_invalid_usage_and_configurable_labels(self):
        c=Clock(); m=TurnMetrics(clock=c,phase_prefixes=("stage",),duration_stages=("prep",))
        m.begin(1,"local","text",0)
        for x,y in ((-1,2),(True,1),(None,2),(1,1.5)): m.add_tokens(1,input_tokens=x,output_tokens=y)
        m.duration(1,"prep",6); m.duration(1,"prep",8)
        m.duration(1,"stt_duration",5)
        m.duration(1,"bad",float("nan"))
        c.t=.1; m.mark(1,"stage_start"); c.t=.2; m.mark(1,"stage_end")
        c.t=.3; m.mark(1,"turn_failed"); m.end(1)
        s=m.summary()[0]
        self.assertEqual(s["latency"]["stage_duration_ms"]["p95_ms"],100)
        self.assertEqual(s["latency"]["prep"]["p95_ms"],6)
        self.assertNotIn("stt_duration",s["latency"])
        self.assertEqual(s["usage"]["n"],0)
        self.assertEqual(s["failed"],1)
        with self.assertRaises(ValueError): TurnMetrics(max_samples=0)
    def test_partial_stage_missing_and_unknown_turn_ignored(self):
        c=Clock(); m=TurnMetrics(clock=c)
        m.mark(99,"llm_start"); m.end(99)
        self.assertEqual(m.summary(),[])
        m.begin(1,"local","text",0); c.t=.1; m.mark(1,"memory_start")
        c.t=.2; m.end(1)
        self.assertNotIn("memory_duration_ms",m.summary()[0]["latency"])

if __name__=="__main__": unittest.main()
