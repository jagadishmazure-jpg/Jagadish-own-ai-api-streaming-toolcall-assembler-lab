"""Evaluation gate: fragmented stream yields exactly one valid event."""
from streaming_toolcall_assembler import Chunk, ToolCallAssembler
chunks=[Chunk("c1",0,name_fragment="get_",arguments_fragment='{"ci'),
        Chunk("c2",1,name_fragment="ping",arguments_fragment="{}",finish=True),
        Chunk("c1",0,name_fragment="weather",arguments_fragment='ty":"Oslo"}',finish=True)]
events=ToolCallAssembler().feed_many(chunks)
checks=[len(events)==2,events[0].name=="ping",events[1].arguments=={"city":"Oslo"}]
print(f"streaming-assembler gate: {sum(checks)}/{len(checks)} checks passed")
raise SystemExit(0 if all(checks) else 1)
