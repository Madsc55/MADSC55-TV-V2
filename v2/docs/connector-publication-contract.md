# Connector-only publication contract

Owner-authorized channel/category changes and verified Turkish/Turkic discoveries use the existing v2/turkic_auto_pipeline.py policy and proposal engines. CI prepares proposals and evidence only; it does not open or merge PRs, and must not receive V2_PLAYLIST_PUBLISH_TOKEN.

The external GitHub connector operator must fetch current main, check the exact SHA-bound authorization or reviewed evidence, prepare the proposal, verify canonical M3U and parts reconstruct byte-for-byte, commit only the reviewed files to a separate branch, open a PR, verify Offline CI and Production Security Gate on the exact head, and merge through the connector. Never directly push main. Never invent AV or language evidence. Preserve the active foreign archive checkpoint and exclusions, and do not re-add deleted/broken archived URLs.

For new discoveries, enforce Turkish/Turkic scope, authenticated exclusion archive and real AV evidence before proposing additions to YEDEKLER. PR #845 provides policy primitives, not a fully wired physical add/edit/archive pipeline. Unsupported operations must fail closed rather than silently publish. The external connector is not callable from GitHub Actions; unattended discovery publication requires an external operator/automation with connector access. This document does not create that automation.

The owner prefix preparation job now uploads a proposal artifact instead of invoking a publisher credential. No canonical playlist change occurs merely by generating the artifact.
