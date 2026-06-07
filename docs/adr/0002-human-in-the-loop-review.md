# ADR 0002: Human Review Owns Final Classification

## Status

Accepted

## Context

Support triage affects customer communication, prioritization, and team workload. AI output should speed up work but should not silently override human judgment.

## Decision

AI triage writes suggested category, priority, team, summary, reply, and confidence. Reviewers can edit these fields, and changes are recorded in audit logs.

## Consequences

- The product is framed as an operations workflow, not a chatbot.
- Audit logs make reviewer decisions explainable.
- Escalation can be protected by role rules.
