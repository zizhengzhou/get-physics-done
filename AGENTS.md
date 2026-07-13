# GPD Contribution Guidance

## Architecture Boundaries

* Keep physics contracts, conventions, state semantics, and verification rules
  in the canonical source.
* Implement runtime-specific syntax, tools, permissions, and packaging in
  adapters or projection modules.
* Do not edit generated runtime artifacts as source files.
* Preserve public command names and project schemas unless a versioned
  migration is part of the change.

## Verification

* Run focused tests for the changed subsystem before the full suite.
* Exercise install, reinstall, rollback, and uninstall changes on Windows as
  well as POSIX paths.
* Treat engineering tests and physics validation as separate evidence.
* Validate installed prompt size and content, not only canonical Markdown.

## Repository Hygiene

* Do not treat prompt metadata as a permission boundary.
* Keep generated artifacts and their source contracts synchronized.
* Run `markdownlint.cmd` after material Markdown edits when it is available.
* Preserve user-created runtime files during install and uninstall operations.
