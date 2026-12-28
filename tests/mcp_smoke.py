"""Optional live stdio round trip. Run after installing requirements-mcp.txt."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT=Path(__file__).resolve().parents[1]


async def main():
    cmd=StdioServerParameters(command=sys.executable,args=[str(ROOT/"skills/founder/scripts/mcp_server.py")])
    async with stdio_client(cmd) as (reader,writer):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            names={v.name for v in (await session.list_tools()).tools}
            numbers=json.loads((ROOT/"examples/product/numbers.json").read_text())
            customer=json.loads((ROOT/"examples/customer.json").read_text())
            cases={"economics":{"numbers":numbers},"numbers_schema":{},
                   "buyer_cards":{"customer":customer,"count":2},
                   "stress_test":{"numbers":numbers,"runs":5},
                   "price_thresholds":{"answers":[dict(too_cheap=1,cheap=2,expensive=3,too_expensive=4)]},
                   "business_plan":{"project":{"project":numbers["project"]},"sections":{},"numbers":numbers}}
            assert names==set(cases)
            for key,args in cases.items():
                answer=await session.call_tool(key,args)
                assert not answer.isError and answer.content,answer
                if key=="economics":
                    assert "19400" in answer.content[0].text
                print(key,"OK")


if __name__=="__main__":
    asyncio.run(main())
