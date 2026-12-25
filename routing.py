"""Replay the public evidence for choosing the sensor evaluation path."""
import json
from pathlib import Path
from review import ID, check_schema, require

FACILITY = "DATACENTER_TELEMETRY_VERIFY_GENERAL"


def check_path(log):
    expected = [
        ("telegraph_find_intents", {"search":"telemetry","limit":4}),
        ("telegraph_intent", {"intent":ID}),
        ("telegraph_intent", {"intent":FACILITY}),
        ("telegraph_ranking", {"intent":ID,"limit":3}),
    ]
    require(len(log)==len(expected), "incomplete trace")
    for call,(tool,args) in zip(log,expected):
        require(call["request"]==dict(name=tool,arguments=args),"different call")
        require(call["method"]=="tools/call" and call["server"]["version"]=="2.4.4","wrong client route")
        require(call["endpoint"]=="https://devnode.telegraphprotocol.com","unexpected node")
    choices,sensor,other,ranking=[entry["selection"] for entry in log]
    require({ID,FACILITY} <= {item["intent"] for item in choices},"search did not find both")
    require(sensor["intent"]==ID and other["intent"]==FACILITY,"schema substitution")
    check_schema(sensor)
    fields={p["name"] for p in other["params"] if p["required"]}
    require(fields=={"facility"}, "wrong comparison schema")
    require(ID in ranking["ranks"],"no ranking evidence for sensor")
    return (sensor["miners"],other["miners"],ranking["epoch"])


if __name__=="__main__":
    trace=json.loads(Path(__file__).with_name("mcp-routing.json").read_text())
    a,b,e=check_path(trace)
    print(f"Device: sensor + metric ({a} miners). Facility: facility ({b} miners). Ranking epoch: {e}.")
    print("The device examples target the sensor intent. No provider answer was purchased.")
