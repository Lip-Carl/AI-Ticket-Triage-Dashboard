# ADR 0003: Support Both Synchronous and Asynchronous Triage

## Status

Accepted

## Context

Small batches are convenient to run synchronously, but real AI triage can be slow, fail partially, or hit provider limits.

## Decision

Keep the synchronous endpoint for simple demos and add asynchronous triage jobs for production-style workflows. Jobs track progress, ticket-level failures, cancellation requests, and retry of failed tickets.

## Consequences

- The app demonstrates long-running workflow handling.
- Partial success is visible instead of hidden behind one API response.
- The in-process worker is intentionally lightweight for local demos; production deployments could replace it with Celery, RQ, or a managed queue.
