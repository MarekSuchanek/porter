# 0001: One Rust core for the CLI and a Tauri + Svelte GUI

**Status:** Accepted · **Date:** 2026-10-23 · **Plan:** [PLAN, Stack](../../PLAN.md#stack)

## Context

Porter has to be fast (streaming listings, concurrent chunked transfers), ship as one binary
per OS for the CLI and a small app for the GUI, and offer the same operations under the same
names in both.

## Decision

A Rust workspace: `porter-core`, `porter-backends` and `porter-jobs` hold all behaviour;
`porter-cli` and `porter-gui` are thin front ends over them. The GUI is Tauri 2 with a
Svelte 5 + TypeScript UI in `ui/`, using the OS's own webview.

## Consequences

- The CLI and the GUI cannot drift apart: both call the same jobs and providers.
- Porter deviates from the workspace conventions (Python backends, Elm frontends); its
  workspace notes record this.
- The UI gets an in-memory mock backend (`ui/src/lib/mock.ts`) so it can be developed in a
  plain browser; it has to follow the Tauri commands.
- Every platform needs its own build (CI and the release run on Linux, macOS and Windows).
