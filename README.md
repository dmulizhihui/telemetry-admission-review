# What entered the sensor evaluation pool?

[Mission 11](https://github.com/telegraphprotocol/bounties/issues/199) · Season II Part 2 · Evaluation Pool Material · Ethereum Sepolia devnode

A robotics operator sees a green gateway status and needs to know whether a sensor reading is fit for use. Data delivery, freshness, calibration and the device verification verdict can disagree. This contribution separates those questions in synthetic telemetry scenarios. No equipment or live customer data was used.

## Accessible walkthrough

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
