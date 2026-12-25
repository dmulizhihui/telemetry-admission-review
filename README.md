# What entered the sensor evaluation pool?

[Mission 11](https://github.com/telegraphprotocol/bounties/issues/199) · Season II Part 2 · Evaluation Pool Material · Ethereum Sepolia devnode

A robotics operator sees a green gateway status and needs to know whether a sensor reading is fit for use. Data delivery, freshness, calibration and the device verification verdict can disagree. This contribution separates those questions in synthetic telemetry scenarios. No equipment or live customer data was used.

## Official entry and accessible demo

**First two website submissions, 25 December 2026.** The first 15 admitted items appeared individually in My submissions. Another eight items cover maintenance and instrument faults. Seven of those passed admission, one was marked off intent and is excluded. Across both sets, 22 of 28 items passed admission. These counts track material checks only. They do not establish final judging, activation or rewards. Each panel in the official entry form identifies a separate row under this one project.

| Website batch, UTC | Stored | Admitted | Awaiting review | Off intent |
| --- | ---: | ---: | ---: | ---: |
| 04:32:32 | 1 | 1 | 0 | 0 |
| 04:35:22 | 6 | 5 | 1 | 0 |
| 04:37:22 | 7 | 4 | 3 | 0 |
| 04:38:26 | 6 | 5 | 1 | 0 |
| 04:47:26 | 1 | 1 | 0 | 0 |
| 04:48:10 | 3 | 2 | 0 | 1 |
| 04:49:10 | 4 | 4 | 0 | 0 |
| Total | 28 | 22 | 5 | 1 |

**Try the reasoning in under three minutes.** Run the following with Python 3.10 or newer in this directory. Everything in this demo works offline. The toy reading is independent of the private items.

```sh
python3 walkthrough.py
python3 corroboration.py
python3 routing.py
python3 -m unittest -v
```

1. The toy value 6.75 with uncertainty 0.05 first passes. The next three changes independently break freshness, leave device verification unknown, or widen the possible value beyond the calibrated interval. The decision trace distinguishes an unknown verdict from an explicit failure. This example is a teaching aid, not a universal policy. The private cases each specify their own rules.
2. Follow the [four MCP calls](mcp-routing.json). Searching telemetry identified several competing definitions. The sensor route requires sensor and metric. The facility route instead requires facility. The sensor route matched the supplied instrument observations. Its published judgment schema and active ranking justified targeting this pool. The final call found three ranked providers at epoch 270. Times are measured locally for free discovery. These calls did not purchase inference. The log retains selected result fields, plus SHA-256 digests of the original response text, with no secrets or protected rows.
3. Tests include 1,296 combinations using an integer oracle against decimal arithmetic in the toy checker. Other tests exercise mismatched routes, invalid inputs, negative uncertainty, missing evidence and incorrect accounting. To repeat the live schema check, follow the MCP instructions below. The organiser can inspect the selected IDs through the protected evaluation pool.

### Does receiving more packets make the evidence stronger?

The second toy demo in [corroboration.py](corroboration.py) expects two independent verified instruments. A repeated packet gives one vote. A second instrument whose age equals the limit raises the count to two. A conflicting value at the same device timestamp drops the count to one again. This rule is specific to the demo. Each simulated device has one clock and at most one true value per timestamp. Authentication is an input verdict.

The original 19 public tests include every ordering of two four-message traces. In one, stale evidence cannot mask a new conflict. In the other, a more recent unambiguous reading restores the vote. These examples use separate inputs from the protected pool. For each new private case, I checked the expected decision, a plausible wrong alternative and a changed condition with a different outcome.

All website data was AI-assisted, original and declared synthetic. Synthetic items have unverified source provenance under the protocol. Platform admission is a separate determination. No real hardware, sensitive data or external model service was needed for the local checks. No payment was sent. The website totals are a dated observation of the portal, separate from the original snapshot verified by review.py.

## Event-time evidence for the additional batches

The original 22 were individually listed in My submissions and subsequently marked eligible in the material registry. New submissions use the same website identity. Their individual row IDs and admission batches appear in the private review panels. Treat the first table as a snapshot of the first two submissions only.

Run `python3 replay.py` for a separate, offline logistics fixture with device position in whole millimetres. At tick 13, the latest position is outside the permitted band. Late history and retransmission at ticks 14 and 15 cannot make it valid. A correction first known at tick 16 changes the decision. Repeating it at tick 18 cannot make it fresh. The raw value, acquisition time, time known to the observer and version are separate facts.

[Seven additional tests](test_replay.py) cover freshness bounds, consistent identity, delivery cutoffs, missing evidence and correction order. One check tries all 120 storage permutations of five messages at four cutoffs. The answer may change with the information available at a cutoff. It must be independent of the order of rows in the log. The examples are synthetic, use one clock and rely on supplied verification verdicts. They do not query a physical device.

The new private contributions also use controlled measurement fixtures. I independently calculated the decisive condition for each candidate, checked that changing a relevant input changes the expected answer and paired the reference with a plausible error. The public tests illustrate this method on unrelated inputs. They do not establish which protected items will make it into a scorecard.

## Earlier development evidence

The following 18 items belong to the separate script-based contributor identity recorded on the [original GitHub review](https://github.com/telegraphprotocol/bounties/issues/199#issuecomment-8055728722). They are linked for provenance only, excluded from the website totals and never resubmitted. The commands below check that earlier set.


**1. Inspect the network contract.** I ran the official Telegraph MCP 2.4.4 server over stdio and called `telegraph_intent` for `SENSOR_TELEMETRY_VERIFY_GENERAL`. [Captured request and selected response fields](mcp.json) show a judgment intent with two required parameters, a numeric value and an observation timestamp. The recorded schema call took 1,817 ms. This established the evaluation path and exposed why generic numerical answers alone can be insufficient. The free metadata call did not buy a miner answer.

**2. Reproduce the evidence.** From this checkout with Python 3.10+:

```sh
python3 -m unittest -v
python3 review.py
python3 review.py --live
```

The first command also checks failure paths including a truncated page, duplicate or substituted IDs, contributor mismatch and schema drift. The second checks the captured public metadata. The last makes two read-only GET requests. It distinguishes later state changes from new IDs. No wallet, API key, resident service or Python package installation is needed.

To repeat the MCP step in a clean home with Node 22+:

```sh
npm install --ignore-scripts --no-save --no-audit --no-fund @telegraphprotocol/telegraph-protocol-mcp@2.4.4
node probe.cjs
```

**3. Read the outcomes.** The node stored all 18 signed evaluation items, with no duplicate at ingestion. It then performed a separate material check. The [public status snapshot](snapshot.json) records the following counts on 25 December 2026.

| Upload | Stored | Admitted | Awaiting review | Off intent |
| --- | ---: | ---: | ---: | ---: |
| Initial reference set | 10 | 1 | 6 | 3 |
| Independent pilot | 1 | 1 | 0 | 0 |
| Additional diagnostics | 7 | 7 | 0 | 0 |
| Total | 18 | 9 | 6 | 3 |

The first set exposed a mismatch between calculating sensor metrics and verifying a feed. Some cases identified by the checker were underspecified for the target task. The later sets use independent, self-contained records with explicit verification criteria. No earlier question was resubmitted. This is a small descriptive comparison across different inputs. It cannot establish a general admission rate.

**4. Check provenance and limitations.** All rows are original synthetic preference pairs with reference answers, declared as synthetic. The data and tooling were developed with AI assistance. Numerical references were checked separately with time, decimal, set and sequence calculations. Later examples used independent component verdicts, with a missing verification distinguished from a failed one. The private checks rejected 60 altered first-set controls and 24 changed component verdicts. No private evaluation prompt, reference answer or model output is included here. Public tests verify receipt accounting and interface compatibility. Semantic review remains with the organisers.

The [official read-only endpoint](https://devnode.telegraphprotocol.com/api/evalpool/submissions/mine?submitter=0x3aBd4D90050a446744232ff8497AD5a14437D09f&intent_id=SENSOR_TELEMETRY_VERIFY_GENERAL) returns IDs and status only. The test identity signed the upload contents off-chain. These are not spending transactions. Total spend was zero. Admitted items still have to enter an eligible snapshot. No ranking, payment or award is claimed.

The verifier and documentation are under [Apache-2.0](LICENSE). Node metadata is reproduced as verification evidence from the [Telegraph evaluation interface](https://anjoman.ai/docs/scoring/contribute-evaluation-data).
