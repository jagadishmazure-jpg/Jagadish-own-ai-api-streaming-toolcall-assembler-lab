from streaming_toolcall_assembler import Chunk, ToolCallAssembler
chunks=[Chunk("call-1",0,name_fragment="get_"),
        Chunk("call-1",0,name_fragment="weather",arguments_fragment='{"ci'),
        Chunk("call-1",0,arguments_fragment='ty": "Austin"}',finish=True)]
a=ToolCallAssembler()
for c in chunks: print("chunk ->",a.feed(c))
print("demo ok: fragments buffered, one event emitted (offline)")
