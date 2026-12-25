"""Check an eval-pool snapshot and optionally re-read the testnet node. No wallet."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
NODE = "https://devnode.telegraphprotocol.com"
ID = "SENSOR_TELEMETRY_VERIFY_GENERAL"
ADDRESS = "0x3aBd4D90050a446744232ff8497AD5a14437D09f"
EXPECTED = "d5acb66a0cf365f993fb2835e3e4e15db74624f53daa1be06b5fcbca94eeabbd"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(source):
    return json.loads((ROOT/source).read_text(encoding="utf8"))


def tally(data, exact=False):
    require(data["submitter"].casefold() == ADDRESS.casefold(), "different contributor")
    rows = data["rows"]
    require(len(rows) == data["count"], "partial page")
    require(all(r["intent_id"] == ID for r in rows), "different intent")
    ids = {r["row_hash"] for r in rows}
    require(len(ids) == len(rows), "duplicate row")
    require(all(len(s) == 64 and int(s,16) >= 0 for s in ids), "bad row ID")
    digest = hashlib.sha256("\n".join(sorted(ids)).encode()).hexdigest()
    if exact:
        require(digest == EXPECTED, "different set of submissions")
    return Counter((r["status"],r.get("reason_code") or "") for r in rows)


def display(counts):
    for (state,why),n in sorted(counts.items()):
        print(f"{state:14} {n:3} {why}")


def check_schema(metadata):
    require(metadata["intent"] == ID and metadata["kind"] == "judgment", "wrong serving path")
    request = {(p["name"],p["type"]) for p in metadata["params"] if p.get("required")}
    require(request == {("sensor","string"),("metric","string")}, "incompatible request")
    response = {p["name"]:p["type"] for p in metadata["answer_fields"]}
    require(response.get("value") == "number" and response.get("observed_at") == "datetime",
            "missing measurement or timestamp")


def fetch(suffix):
    with urllib.request.urlopen(NODE+suffix,timeout=20) as connection:
        return json.load(connection)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true",help="two read-only devnode requests")
    args=p.parse_args()
    proof=read("mcp.json")
    require(proof["request"]["name"] == "telegraph_intent", "wrong tool")
    check_schema(proof["result"])
    print("Captured MCP schema is compatible.")
    past=read("snapshot.json")
    counts=tally(past,exact=True)
    print("Captured row states")
    display(counts)
    if args.live:
        q=urllib.parse.urlencode({"submitter":ADDRESS,"intent_id":ID})
        current=fetch("/api/evalpool/submissions/mine?"+q)
        current_counts=tally(current)
        before={r["row_hash"]:r["status"] for r in past["rows"]}
        now={r["row_hash"]:r["status"] for r in current["rows"]}
        require(before.keys()<=now.keys(),"one or more original IDs are missing")
        print("Live row states")
        display(current_counts)
        print("Changed states:",sum(now[h]!=state for h,state in before.items()))
        print("Additional rows:",len(now)-len(before))
        detail=fetch("/engine/v1/intents/"+ID)
        check_schema({"intent":detail["intent_name"],"kind":detail["class"],
                      "params":detail["request"]["params"],"answer_fields":detail["response"]["fields"]})
        print("Current devnode schema is compatible.")


if __name__=="__main__":
    main()
