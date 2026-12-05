# GMCP+ 1.0: specification outline

Status: outline only. Each section is a placeholder to be written and reviewed.

## 1. Scope and goals
- What GMCP+ adds to GMCP 1.0 and what it leaves alone.
- Neutrality: nothing in this spec names a server or client product.

## 2. Wire layer (GMCP 1.0, unchanged)
- Telnet option 201 framing, package names, JSON payloads.
- `Core.Hello`, `Core.Supports.Set`, `Core.Supports.Add`, `Core.Supports.Remove`.
- Rules a client must follow for packages it does not know (ignore them).
- Lineage and credit: see [references/README.md](references/README.md) (GMCP and its lineage).

### 2.0 Naming and case
- Package and message names are dotted, and each segment starts with an
  uppercase letter, as in `Core.Hello` and `Core.Supports.Set`. The mudstandards
  examples follow this style: [Core](https://mudstandards.org/gmcp/core).
- Whether this is called CamelCase or TitleCase is a wording choice. The rule
  is that each segment starts uppercase.
- Name matching is case-insensitive. The Achaea spec says so for module and
  message names (see [references/sources.md](references/sources.md)).
- JSON keys are case-sensitive. **Open:** mudstandards mixes forms (the Core
  example uses `"Client"` and `"Version"`, its schema uses `"client"` and
  `"version"`). The spec must choose one and state it.

### 2.1 How this spec reads GMCP 1.0
- States which GMCP behaviour we rely on and cite the reference text for each.
- Where GMCP leaves a detail open (for example, an empty payload or a
  repeated `Core.Supports.Set`), we say how GMCP+ reads it and why.
- Status: to write. The primary GMCP reference text is not yet linked in
  [references/sources.md](references/sources.md).

### 2.2 How Mudlet reads GMCP
- Describes Mudlet's handling of GMCP messages and its `Client.*` packages,
  as far as it affects interoperability: `Client.GUI` (auto-install after
  login), `Client.Media` (MCMP), and `.mpackage` packages.
- Each Mudlet behaviour is cited from Mudlet's own documentation, not from a
  summary.
- Status: to write. Several Mudlet sources are still unverified (see
  [references/sources.md](references/sources.md)).

### 2.3 Packages built on GMCP by others
- Lists packages from other lineages that GMCP+ accepts as aliases, with the
  condition for each (for example, `Client.GUI` and `Client.Media`).
- Each entry names its origin and licence in [references/README.md](references/README.md).

## 3. Negotiation and feature versions
- The `GNext.Core` handshake: version, feature list, and what a server may send.
- Versioning per package: each package carries its own version. There is no
  protocol version number on the wire.

## 4. GNext packages
- `GNext.Core`: handshake and feature list.
- `GNext.Cmd`: command catalogue, typed arguments, replies.
- `GNext.Subscribe`: subscriptions with snapshots, merge patches, sequence and epoch checks, resync.
- `GNext.Layout`: declarative presentation (regions, widgets, fallbacks).
- Further packages to be listed as they are specified.

## 5. Declarative layout
- Regions, widgets, theme tokens, responsive hints.
- A layout is offered in one or more variants (graphical, terminal, panel list).
- Fallback rules: how a client degrades what it cannot draw.

## 6. Packages
- The `package.xml` manifest: identity, version, required GNext features, entry points.
- Entry points: Lua, JavaScript, or both. One entry point per language.
- Terminal-capability variants: one layout, several capability targets, or
  separate layouts per capability.
- Panel-list fallback: a package may offer a plain list of panels or widgets
  for clients that do not want the full graphical layout, and the client may
  choose predefined panels or widgets from its own settings instead.
- Archive: zstd-compressed container with `package.xml` at the root.
- Signatures (ed25519), hashes (sha256), pinning, and sandbox limits.

## 7. Permissions and sandboxing
- What a package may read and do, and when a client must ask.

## 8. Compatibility
- Behaviour for clients without GNext.
- Behaviour for servers without GNext.
- Alias policy for namespaces introduced by other clients (for example Mudlet's
  `Client.*` packages): which are accepted as aliases and under what conditions.

## 9. Open questions
- Whether Client.GUI and Client.Media are adopted as aliases or re-specified.
- Final name of the presentation library (the standard names the layout, not
  the library that draws it).

## Appendix A. Message catalogue
## Appendix B. Changes from GMCP 1.0
