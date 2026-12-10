# 0003: Remote secrets live in the OS keychain

**Status:** Accepted · **Date:** 2026-10-23 · **Plan:** [PLAN, Core concepts](../../PLAN.md#core-concepts)

## Context

Remotes need passwords and secret keys. Profiles are stored in `config.toml` in the OS
config directory, a plain file that is easy to copy, sync or commit by mistake.

## Decision

Each remote has at most one secret, stored with the `keyring` crate in the OS keychain
(macOS Keychain, Windows Credential Manager, Secret Service) under service `porter`,
account `remote/<name>`. It never goes into `config.toml`. `PORTER_SECRET_<NAME>`
overrides the stored secret for scripts and CI, where there is no keychain.

## Consequences

- The config file holds nothing secret and can be shared or backed up as it is.
- On Linux, secrets need a running Secret Service; without one, use `PORTER_SECRET_<NAME>`.
- Moving to another machine means adding the secrets again (`--ask-secret`).
