# 0002: OpenDAL for SFTP, S3 and FTP; pure-Rust clients for SMB and NFS

**Status:** Accepted · **Date:** 2026-10-23 · **Plan:** [PLAN, Milestones M3 and M6](../../PLAN.md#milestones)

## Context

Porter reaches remotes through its own `Provider` trait. Writing every protocol client
itself is out of reach; the libraries differ in what they cover and how portable they are.

## Decision

- SFTP, S3 and FTP go through Apache OpenDAL, one provider wrapping its operators.
- SMB 2/3 uses the pure-Rust `smb` crate.
- NFSv3 uses the pure-Rust `nfs3_client`, so no libnfs FFI is needed.

## Consequences

- More OpenDAL services (WebDAV, Azure Blob, GCS) can be added cheaply; they are not wired up yet.
- OpenDAL's SFTP drives the system `ssh`: key or agent only, and Unix-only. Windows builds
  must compile without SFTP; a russh-based backend would lift that.
- Remotes keep neither mtimes nor permissions, S3 and FTP moves are copy + delete, and the
  engine does not yet use server-side copy.
- SMB guests can read but not write; NFS needs an `insecure` export and has no NFSv4 or Kerberos.

## Alternatives rejected

- libnfs bindings for NFS: an FFI dependency that complicates Windows builds; the plan asked
  for pure-Rust alternatives first.
