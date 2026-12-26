import unittest
from streaming_toolcall_assembler import *
def weather_chunks():
    return [Chunk("call-1",0,name_fragment="get_"),
            Chunk("call-1",0,name_fragment="weather",arguments_fragment='{"ci'),
            Chunk("call-1",0,arguments_fragment='ty": "Austin", "units": "metric"}',finish=True)]
class TestAssembler(unittest.TestCase):
    def test_single_event_emitted(self):
        events=ToolCallAssembler().feed_many(weather_chunks()); self.assertEqual(len(events),1)
    def test_name_reassembled(self):
        self.assertEqual(ToolCallAssembler().feed_many(weather_chunks())[0].name,"get_weather")
    def test_arguments_parsed(self):
        e=ToolCallAssembler().feed_many(weather_chunks())[0]
        self.assertEqual(e.arguments,{"city":"Austin","units":"metric"})
    def test_no_event_before_finish(self):
        a=ToolCallAssembler(); self.assertIsNone(a.feed(weather_chunks()[0])); self.assertEqual(a.pending_count,1)
    def test_pending_cleared_after_finish(self):
        a=ToolCallAssembler(); a.feed_many(weather_chunks()); self.assertEqual(a.pending_count,0)
    def test_interleaved_calls(self):
        chunks=[Chunk("c1",0,name_fragment="get_weather",arguments_fragment='{"city":'),
                Chunk("c2",1,name_fragment="get_time",arguments_fragment='{"zone":'),
                Chunk("c1",0,arguments_fragment='"Austin"}',finish=True),
                Chunk("c2",1,arguments_fragment='"UTC"}',finish=True)]
        events=ToolCallAssembler().feed_many(chunks)
        self.assertEqual([e.name for e in events],["get_weather","get_time"])
    def test_empty_arguments_become_empty_object(self):
        e=ToolCallAssembler().feed(Chunk("c1",0,name_fragment="ping",finish=True))
        self.assertEqual(e.arguments,{})
    def test_invalid_json_rejected(self):
        a=ToolCallAssembler()
        with self.assertRaises(AssemblerError):
            a.feed_many([Chunk("c1",0,name_fragment="f",arguments_fragment="{oops",finish=True)])
    def test_non_object_arguments_rejected(self):
        with self.assertRaises(AssemblerError):
            ToolCallAssembler().feed(Chunk("c1",0,name_fragment="f",arguments_fragment='["x"]',finish=True))
    def test_empty_name_rejected(self):
        with self.assertRaises(AssemblerError):
            ToolCallAssembler().feed(Chunk("c1",0,arguments_fragment="{}",finish=True))
    def test_chunk_after_finish_rejected(self):
        a=ToolCallAssembler(); a.feed_many(weather_chunks())
        with self.assertRaises(AssemblerError): a.feed(Chunk("call-1",0,arguments_fragment="x"))
    def test_call_id_mismatch_rejected(self):
        a=ToolCallAssembler(); a.feed(Chunk("c1",0,name_fragment="f"))
        with self.assertRaises(AssemblerError): a.feed(Chunk("c2",0,name_fragment="g"))
    def test_negative_index_rejected(self):
        with self.assertRaises(AssemblerError): ToolCallAssembler().feed(Chunk("c1",-1))
    def test_missing_call_id_rejected(self):
        with self.assertRaises(AssemblerError): ToolCallAssembler().feed(Chunk("",0))
    def test_raw_arguments_kept(self):
        e=ToolCallAssembler().feed_many(weather_chunks())[0]; self.assertIn("Austin",e.raw_arguments)
    def test_character_by_character(self):
        text='{"city": "Oslo"}'; chunks=[Chunk("c1",0,name_fragment="get_weather")]
        chunks+=[Chunk("c1",0,arguments_fragment=ch) for ch in text[:-1]]
        chunks.append(Chunk("c1",0,arguments_fragment=text[-1],finish=True))
        self.assertEqual(ToolCallAssembler().feed_many(chunks)[0].arguments["city"],"Oslo")
    def test_reset_clears_state(self):
        a=ToolCallAssembler(); a.feed(weather_chunks()[0]); a.reset()
        self.assertEqual(a.pending_count,0); self.assertEqual(len(a.feed_many(weather_chunks())),1)
    def test_nested_arguments(self):
        e=ToolCallAssembler().feed(Chunk("c1",0,name_fragment="search",
            arguments_fragment='{"filters":{"tags":["a","b"]},"limit":3}',finish=True))
        self.assertEqual(e.arguments["filters"]["tags"],["a","b"])
    def test_unicode_arguments(self):
        e=ToolCallAssembler().feed(Chunk("c1",0,name_fragment="f",
            arguments_fragment='{"city": "Zürich"}',finish=True))
        self.assertEqual(e.arguments["city"],"Zürich")
    def test_two_sequential_indexes(self):
        a=ToolCallAssembler()
        a.feed(Chunk("c1",0,name_fragment="f",arguments_fragment="{}",finish=True))
        e=a.feed(Chunk("c2",1,name_fragment="g",arguments_fragment="{}",finish=True))
        self.assertEqual(e.name,"g")
if __name__=="__main__": unittest.main()
