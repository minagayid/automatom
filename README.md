# Automatom — BriefRunner

[See a sample brief](#demo) · [Run locally](#quick-start) · [Verify the workflow](#verification)

**An agent that turns repetitive requests into reviewable background briefs.**

Automatom is a small, inspectable workflow runtime for professionals who repeat
the same research and status-reporting work every week. Its hackathon agent,
**BriefRunner**, accepts a plain-language request such as “prepare my weekly
competitor brief,” gathers bounded context, drafts a structured brief, and
stops at an explicit human approval boundary before any notification could be
sent.

![Automatom quick reference showing how to draft a weekly brief](docs/previews/quick-reference.jpg)

*Quick reference · Save [the interactive guide](docs/previews/guide.html) and open it locally to copy the example. Follow the setup steps below first.*

## Inspect a draft without sending it

```mermaid
flowchart LR
    A["Weekly request"] --> B["Context"] --> C["Draft brief"]
    C --> D["Human review"]
    style A fill:#16324f,stroke:#16324f,color:#fff
    style C fill:#d1fae5,stroke:#0f766e,color:#134e4a
```

Start the local service with its default settings, then send the sample request to `/demo-runs`. Check the draft and the approval step before considering any notification. The local example needs no cloud credentials.

## Why this matters

Busy teams do not need another chat answer; they need dependable progress on
the repetitive work behind a decision. BriefRunner makes that work visible and
reviewable. The person remains the decision-maker, while the agent handles the
first pass and records what happened.

## How it works

1. A user submits an intent through the FastAPI API.
2. The background runner creates an inspectable workflow run.
3. The Strands Agents SDK path uses two bounded, read-only tools: lookup of
   demo context and brief drafting. With AWS credentials and a Bedrock model,
   this path runs through `BedrockModel`.
4. The default offline mode produces deterministic context so judges can run
   the demo without cloud credentials.
5. The result is `awaiting_approval`; `POST /runs/{runUid}/approve` changes the
   state to `approved` but still leaves `sent: false`. No message is sent
   automatically.

This architecture follows the Strands Agents SDK pattern of composing an
`Agent` with decorated tools, while keeping the demo honest and reproducible.

## Quick start

```bash
cd app
python -m pip install -e ".[test]"
uvicorn main:app --reload --port 8000
```

Use Python 3.11 or later in an isolated environment. For
the deterministic local demo, no AWS credentials are needed. To opt into the
Strands path, install `python -m pip install -e ".[cloud]"` in `app/` and set `AUTOMATOM_AGENT_MODE=strands`, `STRANDS_MODEL_ID` (for
example `amazon.nova-lite-v1:0`), and `AWS_REGION`.

## Demo

```bash
curl -X POST http://localhost:8000/demo-runs \
  -H "content-type: application/json" \
  -d '{"intent":"Prepare a weekly competitor brief"}'
```

In a second terminal, set `RUN_UID` to the returned `runUid` and poll the run.

```bash
RUN_UID='replace-with-the-returned-runUid'
curl "http://localhost:8000/runs/${RUN_UID}"
```

Decode the completed `result` string as JSON to read `agentMode`, `brief`,
`notificationStatus: "pending_approval"`, `approvalRequired: true`, and
`sent: false`. After reviewing the brief, approve it explicitly:

```bash
curl -X POST "http://localhost:8000/runs/${RUN_UID}/approve"
```

Approval is intentionally a state transition, not an automatic outbound
action. A real integration would add a separately authenticated sender after
the approval boundary.

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/workflows` | Create a workflow from intent and steps |
| `POST` | `/runs` | Start a workflow and return immediately |
| `POST` | `/demo-runs` | Start the BriefRunner demo agent |
| `GET` | `/runs/{run_uid}` | Fetch run status and output |
| `POST` | `/runs/{run_uid}/approve` | Approve a prepared result without sending |
| `GET` | `/health` | Check runtime availability |

## Safety and scope

BriefRunner has no arbitrary shell tool, no uncontrolled outbound messaging,
and no claim of live competitor data in offline mode. Its tool surface is
bounded, the output is persisted in SQLite, and every demo notification stops
for human review. Production integrations should add scoped credentials,
sandboxed execution, audit logging, and an authenticated approval workflow.

## Verification

Run from the repository root in the same environment used for setup.

```bash
python -m unittest discover -s tests -v
```

The tests cover the offline brief contract, the approval transition, and the
API-facing camel-case result payload.

## Hackathon submission

- Track: **Professional Agents**
- SDK: **Strands Agents SDK** with an optional Amazon Bedrock model
- Architecture diagram: [PDF](all_things_agentic_architecture.pdf)
- Demo video: [WebM](automatom-hackathon-demo.webm)

## License

MIT

## Additional implementation

The related BriefRunner project is preserved as a self-contained variant under [`variants/automatom-briefrunner/`](variants/automatom-briefrunner/). See the [consolidation index](CONSOLIDATED_PROJECTS.md).
