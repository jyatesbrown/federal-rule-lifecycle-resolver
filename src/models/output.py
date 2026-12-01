from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from ..lifecycle.doctypes import NormalizedType

SCHEMA_VERSION = "1.0"

ResolutionStatus = Literal[
    "resolved", "partial", "ambiguous", "not_found", "conflicting_identifiers", "insufficient_data"
]
Stage = Literal[
    "pre_rule",
    "proposed_comment_open",
    "proposed_comment_closed",
    "final_rule_not_yet_effective",
    "effective",
    "withdrawn",
    "unknown",
]
Confidence = Literal["high", "medium", "low"]
SourceState = Literal[
    "success", "not_queried", "unavailable", "timeout", "authentication_failed", "rate_limited", "parser_failed"
]
InputType = Literal["federal_register_document_number", "federal_register_url", "rin", "docket_id", "query"]

SCOPE_NOTE = (
    "Administrative rulemaking record only (Federal Register and Regulations.gov). Does not reflect court decisions, "
    "injunctions, stays, appropriations riders, enforcement policy or state law unless a Federal Register document "
    "itself announces the change. Not legal advice."
)


class _Model(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    def to_record(self) -> dict[str, Any]:
        return self.model_dump(mode="json", by_alias=True)


class QueryInfo(_Model):
    input_type: InputType = Field(
        description="Which input identified the rulemaking (highest-confidence identifier supplied)."
    )
    input: str = Field(description="The identifier or rule name as supplied.")
    agency: str | None = Field(None, description="Agency filter supplied with a natural-language query, if any.")


class Agency(_Model):
    name: str = Field(description="Agency name as published by the Federal Register.")
    slug: str | None = Field(None, description="federalregister.gov agency slug, e.g. environmental-protection-agency.")


class Action(_Model):
    canonical_title: str = Field(description="Title of the anchor document (latest final rule, else latest proposal).")
    agencies: list[Agency] = Field(description="Agencies responsible for the rulemaking.")
    rins: list[str] = Field(description="Regulation Identifier Numbers (RINs) of the rulemaking, e.g. 2060-AV16.")
    docket_ids: list[str] = Field(description="Regulations.gov-style docket IDs from the official records.")
    cfr_parts: list[str] = Field(description="CFR title/part references, e.g. '40 CFR 60'.")


class CommentPeriod(_Model):
    original_deadline: str | None = Field(description="Comment deadline of the first proposal (YYYY-MM-DD).")
    current_deadline: str | None = Field(description="Latest comment deadline after extensions/reopenings/supplements.")
    extended: bool | None = Field(description="True when an extension, reopening or supplemental proposal moved it.")
    open: bool | None = Field(description="currentDeadline is today or later (as of checkedAt, US Eastern).")


class EffectiveDate(_Model):
    original: str | None = Field(description="Effective date stated by the final rule when published.")
    current: str | None = Field(description="Effective date after any delay documents.")
    delayed: bool | None = Field(
        description="True when a delay document moved the effective date; null if no final rule."
    )


class Lifecycle(_Model):
    current_stage: Stage = Field(
        description=(
            "pre_rule: only an advance notice exists. proposed_comment_open/closed: a proposal exists, no final rule, "
            "latest comment deadline in the future/past. final_rule_not_yet_effective / effective: a final rule exists "
            "and its current effective date is in the future/has passed. withdrawn: an official document withdraws the "
            "action. unknown: official data is insufficient. Extensions, corrections and delays adjust dates; they are "
            "never a stage themselves."
        )
    )
    stage_basis: list[str] = Field(description="Deterministic reasons for currentStage, citing document numbers.")
    proposed_rule_published: str | None = Field(description="Publication date of the first proposed rule (YYYY-MM-DD).")
    comment_period: CommentPeriod = Field(
        description="Original and current comment deadlines and whether comments are open."
    )
    final_rule_published: str | None = Field(
        description="Publication date of the final rule (YYYY-MM-DD); null if none."
    )
    effective_date: EffectiveDate = Field(description="Original and current effective date of the final rule.")
    withdrawn_on: str | None = Field(
        None, description="Publication date of the withdrawal document, if the action was withdrawn."
    )
    latest_official_action_date: str | None = Field(
        description="Publication date of the most recent related Federal Register document."
    )
    latest_official_action: str | None = Field(default=None, description="Document number of the latest action.")


class RelatedDocument(_Model):
    source: Literal["Federal Register"] = Field("Federal Register", description="Official source of the document.")
    normalized_type: NormalizedType = Field(
        description="Document role in the rulemaking, e.g. proposed_rule, final_rule, correction, delay, withdrawal."
    )
    native_type: str | None = Field(description="Federal Register document type verbatim, e.g. Rule, Proposed Rule.")
    native_action: str | None = Field(description="Federal Register action text verbatim, e.g. Final rule.")
    title: str = Field(description="Official document title.")
    document_number: str = Field(description="Federal Register document number, e.g. 2024-00366.")
    publication_date: str | None = Field(description="Federal Register publication date (YYYY-MM-DD).")
    comments_close_on: str | None = Field(None, description="Comment deadline stated by this document (YYYY-MM-DD).")
    effective_on: str | None = Field(None, description="Effective date stated by this document (YYYY-MM-DD).")
    rins: list[str] = Field(description="RINs listed on this document.")
    docket_ids: list[str] = Field(description="Docket IDs listed on this document.")
    source_url: str | None = Field(description="Official federalregister.gov URL of the document.")
    regulations_gov_document_id: str | None = Field(
        None, description="Matching Regulations.gov document ID, when known."
    )
    relation_basis: list[str] = Field(
        description="Evidence linking this document to the rulemaking (same RIN, same docket, correction link)."
    )


class Docket(_Model):
    docket_id: str = Field(description="Regulations.gov docket ID, e.g. EPA-HQ-OAR-2021-0317.")
    title: str | None = Field(description="Docket title from Regulations.gov.")
    agency: str | None = Field(description="Agency acronym from Regulations.gov.")
    rin: str | None = Field(description="RIN recorded on the docket.")
    docket_type: str | None = Field(description="Regulations.gov docket type, e.g. Rulemaking.")
    source_url: str = Field(description="Official regulations.gov docket URL.")


class RegulationsGovInfo(_Model):
    dockets: list[Docket] = Field(description="Regulations.gov docket metadata for the rulemaking.")
    document_count: int | None = Field(description="Proposed/final rule documents in the docket(s); null if unknown.")
    comment_count: int | None = Field(default=None, description="Not retrieved in v1; always null.")


class Ambiguity(_Model):
    kind: str = Field(description="Type of ambiguity, e.g. a docket document carrying a different RIN.")
    detail: str = Field(description="Plain-language explanation citing the documents involved.")


class Resolution(_Model):
    confidence: Confidence | None = Field(
        description=(
            "high: exact document number, exact RIN, exact docket ID or several agreeing identifiers. medium: a single "
            "dominant natural-language match consistent in agency, title and identifiers. low is never returned as "
            "resolved; such queries return status 'ambiguous'."
        )
    )
    matched_by: list[str] = Field(description="Identifiers that matched, e.g. RIN, docket ID, document number.")
    ambiguities: list[Ambiguity] = Field(description="Excluded documents and unresolved conflicts, with reasons.")


class Candidate(_Model):
    title: str = Field(description="Title of a candidate rulemaking document.")
    agency: str | None = Field(description="Agency of the candidate.")
    rins: list[str] = Field(description="RINs of the candidate; retry with one of these.")
    docket_ids: list[str] = Field(description="Docket IDs of the candidate.")
    federal_register_document_number: str = Field(description="Document number to retry with for an exact match.")
    publication_date: str | None = Field(description="Publication date (YYYY-MM-DD).")
    document_type: str | None = Field(description="Federal Register document type.")
    source_url: str | None = Field(description="Official federalregister.gov URL.")


class SourceStatus(_Model):
    status: SourceState = Field(
        description="Result of querying this official API. Anything but success means its data is missing, not empty."
    )
    detail: str | None = Field(None, description="Error detail when the source was not successful.")


class Sources(_Model):
    federal_register: SourceStatus = Field(description="Federal Register API status.")
    regulations_gov: SourceStatus = Field(description="Regulations.gov API v4 status.")


class Billing(_Model):
    billable: bool = Field(description="Whether this run was charged.")
    event_name: str | None = Field(description="Charged event name (rule-resolution) or null.")
    reason: str = Field(description="Why the run was or was not charged.")


class ResolutionResult(_Model):
    schema_version: str = Field(default=SCHEMA_VERSION, description="Output schema version.")
    status: ResolutionStatus = Field(
        description="resolved, partial, ambiguous (see candidates), not_found, conflicting_identifiers or "
        "insufficient_data."
    )
    query: QueryInfo = Field(description="What was asked.")
    checked_at: str = Field(description="When the official sources were queried (ISO 8601, UTC).")
    scope_note: str = Field(
        default=SCOPE_NOTE, description="What this administrative record does and does not reflect."
    )
    action: Action | None = Field(None, description="The rulemaking: title, agencies, RINs, dockets, CFR parts.")
    lifecycle: Lifecycle | None = Field(None, description="Current stage and reconstructed dates.")
    related_documents: list[RelatedDocument] = Field(
        default_factory=list, description="Every Federal Register document linked to the rulemaking."
    )
    regulations_gov: RegulationsGovInfo | None = Field(None, description="Regulations.gov docket metadata.")
    resolution: Resolution = Field(description="How the rulemaking was identified and with what confidence.")
    candidates: list[Candidate] = Field(
        default_factory=list, description="Up to 5 candidates when status is ambiguous; retry with one identifier."
    )
    sources: Sources = Field(description="Per-source status, so an outage is never read as no such rule.")
    billing: Billing = Field(description="Billing decision for this run.")
