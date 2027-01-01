"""Optional local stdio interface. All arguments are data, never file paths."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from mcp.server.fastmcp import FastMCP

from finance import analyse, sensitivity, simulate
from van_westendorp import prices, estimate
from validation import SCHEMA, normalize
from panel import deal
from compile import PARTS, compile_plan

server = FastMCP("Founder Kit")


def plain(value):
    return json.loads(json.dumps(value, default=float, allow_nan=False))


@server.tool()
def numbers_schema() -> dict:
    """Return the strict JSON schema for a single project and channel."""
    return SCHEMA


@server.tool()
def economics(numbers: dict) -> dict:
    """Compute 12 monthly balances and rank break-even levers. Accept numbers_schema inputs or one exported v1 project."""
    numbers = normalize(numbers)
    return plain({"base": analyse(numbers), "sensitivity": sensitivity(numbers)})


@server.tool()
def stress_test(numbers: dict, runs: int = 1000, seed: int = 7,
                delay_min: int = 14, delay_max: int = 28) -> dict:
    """Estimate a conditional cash shortfall share. Delays are in calendar days."""
    return plain(simulate(normalize(numbers), runs, seed, delay=(delay_min, delay_max)))


@server.tool()
def price_thresholds(answers: list[dict]) -> dict:
    """Calculate intersections for strictly ordered too_cheap, cheap, expensive, too_expensive."""
    return estimate([prices(row) for row in answers])


@server.tool()
def buyer_cards(customer: dict, count: int = 20, seed: int = 7) -> list[dict]:
    """Deal 1–100 synthetic scenarios from target, project, segments, behaviours and objections."""
    if not 1 <= count <= 100:
        raise ValueError("count must be 1–100")
    return deal(customer, count, seed)


@server.tool()
def business_plan(project: dict, sections: dict[str, str], numbers: dict) -> str:
    """Compile supplied sections in a disposable directory. No persistent file access."""
    if set(sections)-set(PARTS):
        raise ValueError("Allowed sections: "+", ".join(PARTS))
    numbers = normalize(numbers)
    with TemporaryDirectory() as folder:
        d=Path(folder)
        for key, data in (("project",project),("numbers",numbers)):
            (d/(key+".json")).write_text(json.dumps(data,allow_nan=False),encoding="utf-8")
        for key, body in sections.items():
            (d/(key+".md")).write_text("project: "+project["project"]+"\n"+body,encoding="utf-8")
        return compile_plan(d)[0]


if __name__=="__main__":
    server.run(transport="stdio")
