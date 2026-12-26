"""Buffer fragmented streaming tool-call chunks into one validated event."""
import json
from dataclasses import dataclass

__all__ = ["Chunk","AssembledToolCall","ToolCallAssembler","AssemblerError"]
class AssemblerError(ValueError): pass

@dataclass(frozen=True)
class Chunk:
    call_id: str; index: int
    name_fragment: str = ""; arguments_fragment: str = ""; finish: bool = False

@dataclass(frozen=True)
class AssembledToolCall:
    call_id: str; index: int; name: str; arguments: dict; raw_arguments: str

class ToolCallAssembler:
    def __init__(self): self._buffers = {}; self._finished = set()
    @property
    def pending_count(self): return len(self._buffers)
    def reset(self): self._buffers.clear(); self._finished.clear()
    def feed(self, chunk):
        """Returns an AssembledToolCall on the finishing chunk, else None."""
        if chunk.index < 0: raise AssemblerError("index cannot be negative")
        if not chunk.call_id: raise AssemblerError("call_id is required")
        if chunk.index in self._finished:
            raise AssemblerError(f"chunk after finish for index {chunk.index}")
        buf = self._buffers.setdefault(chunk.index,
              {"call_id":chunk.call_id,"name":"","arguments":""})
        if buf["call_id"] != chunk.call_id:
            raise AssemblerError("call_id changed mid-stream for one index")
        buf["name"] += chunk.name_fragment or ""
        buf["arguments"] += chunk.arguments_fragment or ""
        if not chunk.finish: return None
        del self._buffers[chunk.index]; self._finished.add(chunk.index)
        if not buf["name"].strip(): raise AssemblerError("tool name is empty at finish")
        raw = buf["arguments"] or "{}"
        try: arguments = json.loads(raw)
        except json.JSONDecodeError as e:
            raise AssemblerError(f"arguments are not valid JSON: {e}") from None
        if not isinstance(arguments, dict):
            raise AssemblerError("arguments must be a JSON object")
        return AssembledToolCall(chunk.call_id, chunk.index, buf["name"], arguments, raw)
    def feed_many(self, chunks):
        events = []
        for chunk in chunks:
            event = self.feed(chunk)
            if event is not None: events.append(event)
        return events
