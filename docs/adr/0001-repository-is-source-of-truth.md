<p align="center"><b>English</b> · <a href="0001-repository-is-source-of-truth.fr.md">Français</a></p>

# 0001. The repository is the source of truth

- Status: accepted
- Date: 2026-12-12

## Context

The skills in this repository were first written in a private workspace and copied here by a one-way export. Once the repository accepts issues, pull requests and design decisions from other people, a one-way export would overwrite any accepted contribution at the next copy.

## Decision

This repository is the only place where the public skills are edited. Issues, pull requests, decision records (`docs/adr/`) and the roadmap live here. A maintainer's private customisations (learner profiles, family-specific rules) stay outside the repository and depend on the published skills; they never flow back in.

## Consequences

- Contributors work by fork and pull request against `main`.
- The private workspace installs the skills from a working clone of this repository instead of exporting them.
- Every change goes through review and the automated checks before it reaches `main`.
