import asyncio
import sys

from shapemind.agent.loop import run

question = " ".join(sys.argv[1:])
print(asyncio.run(run(question=question)).model_dump_json(indent=2))
