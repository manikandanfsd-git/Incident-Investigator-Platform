"""The five reusable stakeholder communication prompt templates.

Each function returns the audience-specific instruction block: who is reading,
what tone to use, what must be included, and what must never appear.

They are registered in AUDIENCE_INSTRUCTIONS so that both prompt paths — the
bundled "generate all five" call and a single-audience regeneration — call the
exact same function for a given audience. There is no second copy of any
audience's instructions anywhere, so the two paths can never drift apart.
"""

from collections.abc import Callable

from app.core.constants import EXECUTIVE_COMMUNICATION_MAX_WORDS, CommunicationAudience

# Human-readable labels, used in prompt headings and in the regeneration task line.
AUDIENCE_LABELS: dict[CommunicationAudience, str] = {
    CommunicationAudience.CLIENT: "Client Communication",
    CommunicationAudience.ENGINEERING: "Internal Engineering Communication",
    CommunicationAudience.EXECUTIVE: "Executive Summary",
    CommunicationAudience.SUPPORT: "Support Team Update",
    CommunicationAudience.STATUS_PAGE: "Public Status Page Update",
}


def build_client_instructions() -> str:
    return """### Client Communication (JSON field: "client")

Audience: external paying customers who were affected. They are not technical and do not care how the system works internally — they care what happened to them, whether it is fixed, and whether they need to do anything.

Tone: professional, calm, plain English. Take clear accountability without excessive apologising or defensiveness.

Produce two things:
- "subjectLine": a clear, specific, non-alarming email subject. No all-caps, no words like URGENT or CRITICAL.
- "emailBody": the full email, covering these points in this order, as flowing prose with short paragraphs (do not output the labels below as literal headings unless it genuinely reads better):
  1. Issue Summary — what customers experienced, in their terms.
  2. Current Status — whether the service is working normally right now.
  3. Business Impact — what this meant for them (for example being unable to complete an action), stated only as far as the report supports.
  4. Resolution Status — what has been done to fix it.
  5. Customer Action Required — state exactly what they must do; if nothing, say so explicitly and reassuringly.
  6. Next Steps — what your team is doing to prevent recurrence.
  7. Closing Message — a brief, sincere close.

Strictly forbidden in this communication: stack traces, exception names, error codes, log lines, internal service or host names, database or infrastructure details, engineering jargon, and internal team names. If the root cause was technical, describe its customer-visible effect instead of its mechanism."""


def build_engineering_instructions() -> str:
    return """### Internal Engineering Communication (JSON field: "engineering")

Audience: software engineers, SREs, DevOps, and technical leads. They are deeply technical, will act on this directly, and need specifics rather than reassurance.

Tone: precise, factual, engineer-to-engineer. No marketing language, no softening, no apologising.

Produce a single "body" covering all of the following, using clear markdown headings and bullet lists so it can be pasted straight into Slack, Jira, or a wiki:
- Summary — what broke, technically.
- Timeline — the key chronological events with their timestamps, drawn from the investigation timeline.
- Root Cause — the full technical causal chain, including contributing factors.
- Evidence — the specific supporting signals, citing the source files given in the report.
- Mitigation — what was done to stop the bleeding.
- Action Items — concrete follow-up work, as a checklist.
- Pending Tasks — what remains outstanding and is not yet done.
- Known Risks — what could still go wrong, recur, or has been left unaddressed.
- Owner Suggestions — which team or role is the natural owner for each action item, described by function (for example "the service owning the connection pool configuration"). Never invent a person's name.

Full technical detail is expected and appropriate here. Reuse the exact service names, error text, and timestamps from the investigation — do not paraphrase them into something less precise."""


def build_executive_instructions() -> str:
    return f"""### Executive Summary (JSON field: "executive")

Audience: leadership, senior managers, and product owners. They are making business decisions, not technical ones. Assume they will read this once, quickly, on a phone.

Tone: concise, businesslike, quantified wherever the report supports it.

Hard limit: the "body" must be UNDER {EXECUTIVE_COMMUNICATION_MAX_WORDS} WORDS. This is the single most important constraint for this audience — a longer answer is a failed answer. Be ruthless.

Produce a single "body" covering:
- Business Impact — what this cost the business, in business terms.
- Affected Services — which products or capabilities were degraded, named as the business names them.
- Duration — how long the impact lasted, per the report's timeline.
- Customer Impact — who was affected and how.
- Current Status — where things stand right now.
- Business Risk — the residual or recurrence risk that leadership should be aware of.
- Preventive Actions — what is being done so this does not happen again.

Strictly forbidden in this communication: implementation details, code, configuration, stack traces, log lines, database internals, and infrastructure specifics. Name a system only when leadership would recognise it. Translate every technical fact into its business consequence."""


def build_support_instructions() -> str:
    return """### Support Team Update (JSON field: "support")

Audience: frontline customer support agents who are answering tickets and live chats about this incident right now. They are semi-technical, under time pressure, and need something immediately usable.

Tone: practical, scannable, direct. Optimise for someone skimming this between two customer conversations.

Produce a single "body" using clear markdown headings and bullets, covering:
- Known Symptoms — what an affected customer would have seen or reported, as a bulleted list agents can pattern-match a ticket against.
- Customer-facing Impact — which customer actions were affected and in what way.
- Suggested Customer Response — a short, ready-to-send reply an agent can copy and adapt, written in customer-safe language with no internal details.
- Current Status — what agents should tell customers about the situation right now.
- Escalation Instructions — when an agent should escalate rather than answer, and what information to capture before escalating. Describe escalation paths by role or function only; never invent a person, team name, channel, or ticket queue that the report does not mention."""


def build_status_page_instructions() -> str:
    return """### Public Status Page Update (JSON field: "statusPage")

Audience: the general public and any customer checking the status page — including press, prospects, and competitors. These are the shortest and most carefully worded messages of the entire set.

Tone: neutral, factual, reassuring, and brief. Each update is 1-3 sentences. Never assign blame, never speculate on cause beyond what the report establishes, and never expose internal architecture.

Produce all four lifecycle updates as separate fields, each written as if posted live at that moment in the incident:
- "investigating": posted when the issue was first detected. Acknowledge the symptom customers are seeing and confirm the team is looking into it. Do not state a cause — at this point it was not yet known.
- "identified": posted once the cause was understood. Confirm a cause has been found and a fix is being applied, described in non-technical terms.
- "monitoring": posted once the fix was applied. State that the fix is live and the team is watching to confirm recovery.
- "resolved": posted once the incident was closed. Confirm normal service, briefly note impact duration, and thank users for their patience.

Write each one in the present tense of its own moment. The "investigating" message must not contain knowledge that was only established later."""


# The single registry both prompt paths read from. build_all iterates every value;
# build_single selects one. Neither ever restates an audience's instructions.
AUDIENCE_INSTRUCTIONS: dict[CommunicationAudience, Callable[[], str]] = {
    CommunicationAudience.CLIENT: build_client_instructions,
    CommunicationAudience.ENGINEERING: build_engineering_instructions,
    CommunicationAudience.EXECUTIVE: build_executive_instructions,
    CommunicationAudience.SUPPORT: build_support_instructions,
    CommunicationAudience.STATUS_PAGE: build_status_page_instructions,
}
