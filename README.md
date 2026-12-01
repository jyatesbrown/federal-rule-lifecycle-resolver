# Federal Rule Status & Comment Deadlines — Federal Register

Give a RIN, docket ID, Federal Register document number or URL, or a rule title, and get one JSON record for the whole rulemaking:

- **Data returned:** current stage (proposed with comments open or closed, final but not yet effective, effective, withdrawn), original and current comment deadlines and whether they were extended, final-rule date, original and current effective date and any delay, and every linked Federal Register document with the reason it was linked.
- **Official sources:** Federal Register API (federalregister.gov) and Regulations.gov API v4 (docket metadata).
- **Freshness:** every run queries both APIs live. The Federal Register publishes each business day.
- **History:** every Federal Register document linked to the rulemaking by RIN or docket. That runs from the advance notice or first proposal to the latest correction, delay or withdrawal, as far back as the Federal Register API's online records go.

## Example output (RIN 2060-AV16, EPA oil and gas methane rule)

| Field | Value |
|---|---|
| Current stage | effective |
| Proposed rule published | 2021-11-15 |
| Original comment deadline | 2022-01-14 |
| Current comment deadline | 2023-02-13 (extended) |
| Final rule published | 2024-03-08 |
| Effective date | 2024-05-07 (not delayed) |
| Docket | EPA-HQ-OAR-2021-0317 |
| Match confidence | high (RIN) |

## How to use it

1. Enter one identifier: a **RIN** (`2060-AV16`), **docket ID**, **Federal Register document number**, URL, or a rule title in **Query**.
2. Click **Start**. You get one record per run.
3. If the result is `ambiguous`, rerun with one of the `candidates` identifiers.

## Scope: administrative record only

The record reflects what the Federal Register and Regulations.gov publish. It **does not** reflect court decisions,
injunctions, stays, Congressional Review Act disapprovals, appropriations riders, enforcement policy or state law,
unless a Federal Register document itself announces the change (for example a delay or withdrawal notice). It is not
legal advice. Every record carries this note in `scopeNote`.

## Input

Provide at least one field. Several identifiers are cross-checked against each other.

| Field | Example | Notes |
|---|---|---|
| `federalRegisterDocumentNumber` | `2024-00366` | Highest confidence. |
| `federalRegisterUrl` | `https://www.federalregister.gov/documents/2024/03/08/2024-00366/...` | Document number is read from the URL. |
| `rin` | `2060-AV16` | Regulation Identifier Number. |
| `docketId` | `EPA-HQ-OAR-2021-0317` | Regulations.gov docket. |
| `query` | `Oil and Natural Gas Sector Climate Review` | Rule name. Resolved only when one rulemaking clearly dominates. |
| `agency` | `Environmental Protection Agency` | Optional; narrows a `query`. |

## Output (abridged)

```json
{
  "schemaVersion": "1.0",
  "status": "resolved",
  "query": {"inputType": "rin", "input": "2060-AV16"},
  "action": {
    "canonicalTitle": "Standards of Performance for New, Reconstructed, and Modified Sources and Emissions Guidelines for Existing Sources: Oil and Natural Gas Sector Climate Review",
    "rins": ["2060-AV16"],
    "docketIds": ["EPA-HQ-OAR-2021-0317"]
  },
  "lifecycle": {
    "currentStage": "effective",
    "proposedRulePublished": "2021-11-15",
    "commentPeriod": {"originalDeadline": "2022-01-14", "currentDeadline": "2023-02-13", "extended": true, "open": false},
    "finalRulePublished": "2024-03-08",
    "effectiveDate": {"original": "2024-05-07", "current": "2024-05-07", "delayed": false}
  },
  "relatedDocuments": [
    {"documentNumber": "2024-00366", "normalizedType": "final_rule",
     "relationBasis": ["matching RIN 2060-AV16", "matching docket ID EPA-HQ-OAR-2021-0317"]}
  ],
  "resolution": {"confidence": "high", "matchedBy": ["RIN"]},
  "sources": {"federalRegister": {"status": "success"}, "regulationsGov": {"status": "success"}},
  "billing": {"billable": true, "eventName": "rule-resolution"}
}
```

### Status

| `status` | Meaning | Charged |
|---|---|---|
| `resolved` | One rulemaking identified, lifecycle reconstructed. | Yes |
| `partial` | Identified from an exact identifier; one official system was unavailable but the lifecycle is complete from the other. | Yes (high confidence only) |
| `ambiguous` | A rule name matched several rulemakings; `candidates` lists up to 5 with identifiers to retry. | No |
| `not_found` | No official record matches. | No |
| `conflicting_identifiers` | The supplied identifiers point to different rulemakings. | No |
| `insufficient_data` | Official sources could not support a lifecycle (including a source outage). | No |

### How dates are reconstructed

Comment deadlines and effective dates come from the official DATES text of each Federal Register document first,
then from structured Federal Register fields, then from Regulations.gov. Historical dates are kept: an extended
comment period reports both `originalDeadline` and `currentDeadline`, and a delayed rule reports both `original`
and `current` effective dates. Corrections, extensions and delays adjust dates; they never become the stage.

### How documents are linked

Documents are linked only on strong evidence: the same RIN, the same docket ID, an official correction link, or a
listing in the Regulations.gov docket. Same agency and overlapping CFR parts are recorded as supporting evidence only.
Similar titles never link documents. A document that shares a docket but carries a different RIN is excluded and
noted in `resolution.ambiguities`.

## Pricing

Pay per event: **$0.05 per `rule-resolution`**, charged only for `resolved` results and high-confidence `partial`
results, at most once per run. Ambiguous, not-found, conflicting and insufficient-data results are free apart from
the platform's tiny actor-start event.

## FAQ

- **Does it track court stays or injunctions?** No. It covers the administrative record only (see Scope).

## Development

See `AGENTS.md`. Tests run offline against saved official API responses.
