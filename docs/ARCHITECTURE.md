# Local architecture
Laravel owns authentication, authorization, uploads, review, audit, dataset freezes and
private downloads. Vue 3 and TypeScript use same-origin JSON. MySQL stores metadata
and Unicode in utf8mb4. Use binary-sensitive comparisons for transcription identity.
Start with a CLI and a single CPU worker. Add Redis queues only for sustained job load.

Use private storage outside htdocs for new sensitive artifacts. Bind FastAPI to
127.0.0.1 only with service authentication. Pass opaque page IDs and pipeline versions,
never arbitrary paths or URLs. Resolve IDs under an allowlisted root, reject symlinks,
validate decoded size, page count and format, limit PDF rendering time and memory.
Return polygons, transforms, reading order, warnings and derivative IDs. Deduplicate by
source digest, parameters and engine version. Write atomically, record failures and
retry without mutating sources. Exclude content from logs.

Default Apache must deny this entire tree. Future dedicated host must point solely
to apps/laravel-api/public with narrowly scoped access and no public link to private storage.
Recheck default hosts, aliases and TLS after changes. Avoid starting other servers
in htdocs. Directory denial depends on Apache honoring overrides.

Match Quran candidates using a separate search representation with offsets back to
untouched text. Try exact then normalized substring and fuzzy retrieval. Retain multiple
candidates, mark differences and conflicting verse numbers. Require explicit approval.
