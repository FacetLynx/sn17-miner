from __future__ import annotations

import asyncio
import os
from collections.abc import Coroutine
from typing import Any

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

from miner404.pipeline import run
from miner404.versions import ACTIVE_PLAN

__all__ = ["generate"]


class _Bridge:
    def __init__(self, witness: Any, loop: asyncio.AbstractEventLoop) -> None:
        self._witness = witness
        self._loop = loop

    def _wait(self, call: Coroutine[Any, Any, Any]) -> Any:
        return asyncio.run_coroutine_threadsafe(call, self._loop).result()

    def create(self, *, request_id: int = 0, **params: Any) -> Any:
        return self._wait(self._witness.responses.create(request_id=request_id, **params))

    def render(self, source: str, options: Any) -> bytes:
        return self._wait(self._witness.render(source, options))


async def generate(image: bytes, seed: int, witness: Any) -> str | None:
    bridge = _Bridge(witness, asyncio.get_running_loop())
    return await asyncio.to_thread(run, image, seed, bridge, bridge, ACTIVE_PLAN)
