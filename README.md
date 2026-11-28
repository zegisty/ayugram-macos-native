# AyuGram Native: cloud build packet

Prepared locally; not published, not run, and not an installable app.

This repository contains only UI patches, a theme, and a manually triggered
GitHub Actions workflow. It downloads the exact official AyuGramDesktop v7.2.9
source commit `d4b7546e77f93ac4c9bb53a3fcf7e9ffbbecf1b5` on a GitHub-hosted Mac.
It never uploads an installed application, account data, a Telegram session,
chat records, or local credentials. The API application values in the workflow
are the public example values from the upstream v7.2.9 macOS build instructions.

## Disk boundaries

- No local build or dependency installation is part of this procedure.
- The workflow refuses self-hosted runners and stops if the hosted Mac has
  less than 60 GiB available. It does not delete or change local Xcode files.
- Third-party dependencies are built entirely on the remote Mac. Upstream's
  dependency preparation may still build both architectures there.
- The final application target is Apple Silicon only, Debug, with LTO off.
- Debug symbol stripping and ad-hoc signing happen remotely. This does not
  provide Apple Developer ID signing or notarization.
- An app above 1 GiB or a compressed package above 400 MiB stops the job
  before artifact upload. Only the finished package, checksum, and build
  metadata are uploaded; no dependency cache or intermediate files are uploaded.
- Artifacts expire after one day. Account artifact-storage allowance should
  be checked before launching; do not enable paid runners or increased storage.
- Download only the finished artifact to the Mac after successful compilation.
  Do not download remote dependency trees or the build directory.

## Verified feasibility evidence

An independent builder completed a macOS Universal build of AyuGram v7.2.9
on an ordinary `macos-latest` GitHub-hosted runner. The macOS job succeeded,
including library compilation, application compilation, packaging, and upload.
The overall run failed later in its release-manifest job; its macOS job did
not fail. This distinction was checked via GitHub's jobs API.

- Job: https://github.com/RezoxP/AyuGramDesktop-builder/actions/runs/41918959403/job/126886053430
- Started: 2026-11-04T21:45:01Z
- Completed: 2026-11-05T02:23:49Z
- Artifact: AyuGram-macOS-7.2.9, 284908972 bytes (about 272 MiB).

That is evidence that remote building is feasible, not proof that this new
patch set or workflow has compiled successfully. The first run may need fixes,
may exceed the six-hour job limit, or may stop at the disk-space guard. In any
of these cases, keep work remote and do not silently fall back to a local build.

## Local checks completed

- Source patches applied cleanly to the pinned source and lib_ui revisions.
- Theme regeneration was deterministic and checked text contrast in 12 pairs.
- Workflow YAML parsed and every embedded shell step passed `bash -n`.
- No build, publication, or cloud run was performed during these checks.

## Publication boundary

Using a new public GitHub repository requires the account owner's approval.
The approval should cover creating the public repository, publishing this
packet, and manually starting the workflow. Standard hosted-runner compute is
free for public repositories; private repositories use plan allowances and
can incur charges. No existing repository should be made public.

References:

- https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- https://docs.github.com/en/billing/concepts/product-billing/github-actions
- https://github.com/AyuGram/AyuGramDesktop/blob/v7.2.9/docs/building-mac.md

The original app is retained until the new application has been downloaded,
verified, and tested. This packet is a build candidate, not a validated final app.

Source patches follow the upstream project's license; see LICENSE.
