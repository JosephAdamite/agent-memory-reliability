# AI Agent Memory Reliability

## Research question

How can AI agents retain accurate knowledge over time without relying on outdated or conflicting information?

## Background
An AI receptionist must answer with current business hours after policy changes, even when older records remain in its memory. Similar problems occur with prices, contact details and cancelled services.

## Hypothesis
Version-aware memory consolidation improves current-fact accuracy and reduces stale answers compared with raw history and last-arrival retrieval.

## Experimental design
Generate synthetic business histories spanning multiple sessions, with out-of-order updates, same-version conflicts resolved by source authority, deletions, distractor records and absent facts. Compare raw history, last-arrival retrieval and version-aware resolution. All methods use the same model and question, but different memory representations. Latest version wins, then source authority; deletion produces UNKNOWN. Unseen keys produce UNKNOWN. The expected answer is derived independently from the generated scenario, not from model output.

## Measures
Exact current-fact accuracy, stale-answer rate, correct abstention rate, unsupported answers when facts are absent, and scenario-level breakdowns.

## Limitations
This tests a structured memory store and a single retrieval step, not model-weight learning or autonomous long-term memory. Synthetic events use a known resolution policy. Real-world sources may lack reliable version or authority metadata. Extend to ambiguous timestamps, retrieval recall, adversarial memory, and repeated agent sessions.

**Status:** Expanded AI-assisted research prototype; live-model experiments pending.


## Running the experiment
Python 3.10+; standard library only.

```sh
python -m unittest -v
python experiment.py --backend mock --n 24 --out results/smoke.json
```

Mock responses are scripted fixtures for testing the evaluation harness; mock scores are **not** evidence about AI capabilities.

For a real-model experiment, set ANTHROPIC_API_KEY and ANTHROPIC_MODEL in your local environment (choose a supported model ID), then run:

```sh
python experiment.py --backend anthropic --n 24 --out results/live.json
```

This invokes a paid API. Start small, keep keys out of source control and inspect raw responses. The live API path has not been validated in this revision. Record model ID, code revision, date, sample size and cost before reporting results.

## Research integrity
AI-assisted experimental implementation. No verified live-model findings are claimed. All cases are synthetic; never use employer or customer records. Review the implementation and report failures and limitations as well as successes.
