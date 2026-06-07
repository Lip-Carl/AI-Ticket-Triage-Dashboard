# ADR 0004: Demo RBAC Without Full Authentication

## Status

Accepted

## Context

This portfolio project needs to demonstrate role-based workflow controls without adding the complexity of account creation, password storage, sessions, and production authentication.

## Decision

Use an `X-Demo-Role` header with three roles: Reviewer, Manager, and Admin. The frontend exposes a role switcher. Backend endpoints enforce role checks for prompt changes and escalation.

## Consequences

- The workflow demonstrates authorization boundaries.
- The code avoids pretending demo auth is production auth.
- A real deployment would replace this with identity provider claims and server-side sessions or tokens.
