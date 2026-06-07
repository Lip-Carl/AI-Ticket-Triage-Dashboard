# ADR 0001: Mock AI Mode Is Required

## Status

Accepted

## Context

Portfolio reviewers should be able to run the project without creating an AI account, configuring secrets, or spending money. At the same time, the project should still demonstrate a real provider boundary.

## Decision

The system defaults to deterministic mock mode and supports real OpenAI-compatible chat completions behind the same provider interface.

## Consequences

- Local demos are reliable and cost-free.
- Tests can assert deterministic behavior.
- Real AI mode can be enabled by environment variables without changing application code.
- Mock mode must be documented clearly so nobody mistakes synthetic outputs for production AI quality.
