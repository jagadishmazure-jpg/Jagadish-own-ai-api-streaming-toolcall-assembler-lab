# Own AI API: Streaming Tool-Call Assembler Lab

By Aventure Cloud

## What this teaches
Streaming APIs deliver a tool call in fragments: the function name arrives in
pieces and the JSON arguments arrive character by character. Client code must
buffer fragments per call and emit exactly one complete, validated tool-call
event — never execute a half-written argument string. Interleaved calls
(different indexes) are buffered independently.

```
chunks: name="get_" args='{"ci' ... name="weather" args='ty":"Austin"}' finish
   -> one AssembledToolCall(name="get_weather", arguments={"city":"Austin"})
```

## Honest limits
Fictional chunk shape, in-memory only. Real providers differ in delta fields,
finish reasons, and parallel-call semantics; production code also handles
disconnects, timeouts, and partial-stream recovery. No network is used.

## Run (offline, standard library only)

```bash
python3 demo.py
python3 evaluation_gate.py
python3 -m unittest discover -s tests -v
# or: ~/.local/bin/uv run --with pytest pytest -q
```

No network, no API keys, no cloud resources, and no third-party packages are used.
