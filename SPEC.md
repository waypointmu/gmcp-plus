# GMCP+ 1.0

GMCP+ is an open extension of GMCP (Telnet option 201) for text worlds. It has three
documents. This page is the map, the shared terms, and the decisions that span them.

| Document | Covers | Read it if you |
|---|---|---|
| **SPEC.md** (this document) | Scope, the document map, shared terms, decisions, open questions, versioning, conformance summary, lineage, glossary, limits | want the overview |
| **SPEC.2.PROTOCOL.md** | The telnet option, the handshake, data and subscriptions, places, commands, the messages a package uses, the registries | implement a client or a server |
| **SPEC.3.PACKAGE.md** | Trust and security, permissions, the archive and manifest, layouts, routes, looks, animation, scripts, caching, upload, validation, sound maps | write, review or install a package |

**Numbering.** The first number of a section is its document: 1 for this document, 2 for
SPEC.2.PROTOCOL.md, and 3 for SPEC.3.PACKAGE.md. A reference such as 3.2.17 is in
SPEC.3.PACKAGE.md. Appendices are lettered, and each belongs to the document that defines it.
Appendices B, C, G, H and I are in this document. Appendices A, D, E and F are in
SPEC.2.PROTOCOL.md.

**Shared terms.**

- **World package.** A package a game delivers. Its `scope` is `world`. It runs only in its
  world, with that world's sandbox.
- **Global package.** A package the player installs, which runs in the client itself. Its
  `scope` is `global`. It can ask for more reach than a world package, and only at install.
- **Reach.** The part of the client a package may touch: `World` (its own world), `Client`
  (other worlds and the client's own UI) or `Outside` (the network, files outside its
  folder, processes). A world package never requests `Client` reach.
- **Permission.** A named capability a package declares in its manifest (section 3.1.3).

**Scope of this specification.** GMCP+ defines the wire and the world package. It does not
define global packages or the client's own extension model. Those belong to the client that
runs them, and the package format of section 3.3 is the same for both, with `scope` telling
them apart.

---

## 1.1 Scope and goals

GMCP+ is a superset of GMCP. It keeps the GMCP wire exactly as GMCP defines it,
and adds, on top of it:

1. **Negotiated feature packages** under the `GNext.` namespace: handshake,
   commands, subscriptions with live data, events, places, routes and layouts.
2. **A declarative presentation layout** (`GNext.Layout`): what a game wants
   shown, described as data, that any client may draw or degrade.
3. **A package format**: a signed, sandboxed archive with a `package.xml`
   manifest, one or more entry points in Lua or JavaScript, and variants for
   different terminal capabilities.

GMCP+ does not replace GMCP, does not redefine any GMCP package, and does not
require any particular client library or scripting API.

### 1.1.1 Non-goals

- GMCP+ does not define how a client draws a layout. A library does that. A
  conforming client may draw a layout with any library or none. What GMCP+ does
  define is how a package declares the library it needs, how a client checks it at
  install time, and how a client reports what it cannot draw (sections 3.2.10 and 3.3.10).
- GMCP+ does not define a scripting API. Packages get whatever API their
  client offers, within the limits of section 3.3.
- GMCP+ does not add a new Telnet option. It runs on option 201.
- GMCP+ does not define a client's host ABI. That interface belongs to each client. A
  library binds to it, and the resolution rules in section 3.3.10 use only its version.
- GMCP+ does not define the content of game packages such as `Char.Vitals`;
  those are defined by their own specifications (section 2.1.4).

### 1.1.2 Design principles

1. **Additive.** A GMCP-only client sees nothing new. A GNext client only uses
   what both sides advertise.
2. **Data, not code, on the wire.** Packages run only from signed archives the
   client has verified. Nothing executable arrives as a message.
3. **Degrade, don't fail.** Every feature has a text or panel-list fallback.
4. **Neutral.** No product name appears in normative text.

---

## 1.2 Conformance

There are four levels. A client states which it meets.

| Level | Requires |
|---|---|
| 0: GMCP | Section 2.1. |
| 1: GNext core | Level 0, plus section 2.2 (handshake) and section 2.3 (subscriptions and events). |
| 2: GNext commands | Level 1, plus section 2.4 (commands). |
| 3: GNext presentation | Level 2, plus section 3.2 (layout, routes and looks) and section 3.3 (packages, scripts and caching), and the security rules of section 3.1. |

A client's presentation claim is also made per feature set of cairn (section 3.2.11). A claim of level 3 requires the feature sets `layout` and `widgets`. Other feature sets may be claimed separately.

Within level 3, three feature sets are claimed separately: `layout` and `widgets` (section 3.2.11), and `animation` (section 3.2.17). A client claims `animation` only if it provides the whole of section 3.2.17. The script contract (section 3.3.12) and caching (section 3.3.13) are part of level 3, and each has its own test cases in the conformance set. A conformance test set will accompany the specification (open question O7).

---

## 1.3 Versioning and evolution

- **Editions.** `GNext.Core` carries the edition number. This specification is
  edition `1`.
- **Features.** Each `GNext.*` package has its own version. A feature changes
  version when its message formats change in a way that breaks a client.
- **Additive changes.** A new field or a new package is allowed within a version.
  A client MUST ignore fields it does not know.
- **Deprecation.** A deprecated feature is marked in the specification for at
  least one edition before it is removed.
- **Names.** A GNext name is never reused with a different meaning.

---

## 1.4 Open questions

- **O1. JSON key case.** Lowercase keys (proposed), or another form? See 2.4. Open.
- **O2. `Client.GUI`.** Closed. The mapping is in section 2.5.2.
- **O3. Registry format.** The package registry is separate from this specification. Its format is JSON or XML, and this is not yet decided. This specification does not define it.
- **O4. Manifest and layout schema.** `package.xml` and layout files are XML. The XSD for both is normative and is the next deliverable. Until it is published, the examples define the grammar.
- **O5. Core widget list.** Whether the 11 core widgets in section 3.2.4 are the right set for version 1.
- **O6. Expression language.** Closed. Version 1 has no expression language. Data paths in `bind` and `show_if` only; computation belongs in the package's script.
- **O7. Conformance suite.** Who maintains it, and where it lives.
- **O8. Overlapping mudstandards packages.** `Char.Login` and `Client.Typing` are embedded (section 2.6). `Discord` and `Overland` are not embedded, because packages can declare what they need. `Mudstd.Frame` is adopted (section 3.2.9). `Webview.Open` is refused (section 3.1). Still open: `Mudstd.Resources.*` (whether its definitions become the shared metadata for bars and gauges), `Mudstd.Dialog.*` (dialogue topics, which carry typed commands), and `Loci.Menu` and `Loci.Hotkey` (which overlap with the command catalogue).
- **O9. Lua versions for cairn-lua.** One build compatible with Lua 5.1 and 5.4, or a build per version. Untested: cairn-lua has only been run under Lua 5.1. Decide once a 5.4 interpreter is available to test against. The package side already declares its Lua version per entry (section 3.3.4), so this does not block it.

---

## Decided

- **2026-12-05.** Layouts and manifests are XML. Wire messages, the registry and package data stay JSON.
- **2026-12-05.** Device switches and view targeting are capability-first. A client-specific switch or view is permitted only where capabilities cannot tell clients apart, and must have a capability-based fallback.
- **2026-12-05.** Data integrity (the counter `q`, section 2.3.2.1) is an optional feature, `GNext.Integrity`. Plain data messages (section 2.3.2) are the default.
- **2026-12-05.** cairn is the standard library. Partial implementations declare feature sets (section 3.2.11).
- **2026-12-05.** Subscriptions belong to a session, not to a player. A new session starts empty, and the welcome restores the client's state (section 2.3.1).
- **2026-12-05.** Packages are cached by origin and hash, verified on every load, and never refetched at an address they already have (section 3.3.13).
- **2026-12-05.** Trust is a chain from an embedded root, through scoped intermediates, to attestations (`scanned`, `audited`). Attestations decide whether the player is asked, never what the sandbox allows (section 3.1.6).
- **2026-12-05.** The script API object is `gnext`: `gnext.on`, `gnext.off`, `gnext.subscribe`, `gnext.send` (section 3.3.12). Wire names keep TitleCase.
- **2026-12-05.** The specification is three documents: SPEC.md (the map and decisions), SPEC.2.PROTOCOL.md (the wire) and SPEC.3.PACKAGE.md (packages). Sections carry their document's prefix.
- **2026-12-05.** Package scope is `world` or `global`. GMCP+ defines world packages. Global packages use the same format, and a client defines their reach.
- **2026-12-05.** Permissions are declared in the manifest and requested from the host at install, as an app store does. How well a host enforces them is the host's responsibility, and the format does not depend on it.
- **2026-12-05.** Trust and security come first in SPEC.3.PACKAGE.md. For now the owners hold the root key and sign everything directly.
- **2026-12-05.** A client that does not claim `sandbox` runs only scanned code by default. This is a security setting the player can change on the client.
- **2026-12-05.** A client's state is `Player.Place`, a data package (section 2.3.5). Routes map places to views (section 3.2.18). The context stack and layout apply/clear messages are removed.
- **2026-12-05.** A look is chosen by the player, may be suggested by the game, and falls back to the default. Other looks are theme packages (section 3.2.19).
- **2026-12-05.** Viewscreen is a widget. Its detail is a subscription held while it is on screen (section 3.2.18).
- **2026-12-05.** Uploads follow the file-sharing model: the server decides and the client asks (section 3.3.14).
- **2026-12-05.** Script entries use only the standard language and the core API (section 3.3.12). cairn is optional and never required by an entry.
- **2026-12-05.** Animation is declared in the layout (`<transition>`, `<state>`, `<animate>`) and carried out by the cairn `animation` feature set through `cairn.anim`. Packages ship no tween code. Section 3.2.17.

## 1.5 Internal precursors

CMCP 0.2 and 0.3 were internal design work. They were never deployed, and they
are not external references. Their design documents are kept in the WaypointMU
repository, and GMCP+ takes lessons from them, not their wire names.

---

## Appendix B. Relationship to the CMCP precursor

GMCP+ takes the following from CMCP 0.2 and 0.3, the internal precursor
protocols (section 1.5):

- The package-name rule (2.2), the framing rules (2.2), and the IAC rules.
- The data envelope, merge patches, and sequence rules (4.2).
- The command catalogue and error model (5).
- The layout document, the node model, and the core widget vocabulary, trimmed
  to generic widgets (6).
- The script package model: signing, pinning, verification, upgrade and rollback
  (7).
- The security model (8).

GMCP+ changes these:

- Precursor message names are replaced by `GNext.*` names. The precursor names are
  not part of GMCP+.
- The package manifest is `package.xml`, not JSON.
- The archive is `.gnpk` (`.wpk` is accepted as an alias), with `package.xml` as the first entry.
- Game-specific widgets and content packages are not part of the core vocabulary.

**Mapping from CMCP.** The table gives where each CMCP concept now lives.

| CMCP 0.2 | GMCP+ |
|---|---|
| `Cobra.Console` (ship, console, screen name) | A place of kind `console` in `Player.Place` (section 2.3.5). |
| `Cobra.Console` subscriptions and commands | The views' `reads` (section 3.2.18), and the verbs the player may type. |
| `Cobra.Context` (rooms, away teams, docking, missions) | Places of the game's own kinds (section 2.3.5). |
| `Cobra.Context.Close` | None. Hiding is local, and the game ends a place by changing `places`. |
| Layout pack, screen definition | A package view (section 3.3.3), routed from a place (section 3.2.18). |
| Theme pack | A theme package (section 3.2.19). |
| Theme chosen on the client, server suggests | The `look` setting and the `theme` suggestion (section 3.2.19). |
| `Cobra.Event` | `GNext.Event` (section 2.3.3). |
| Sound pack and era map | `GNext.Sound` and the sound map (section 2.6.3). |
| `Cobra.Welcome.assets` | `GNext.Core.Welcome.assets` (section 2.2.2). |
| `CobraFiles` upload | `GNext.Package.Upload` (section 3.3.14). |

## Appendix C. Lineage and sources

- **GMCP**, from its origins in ATCP and ATCP2 through to GMCP. See
  [references/README.md](references/README.md).
- **mudstandards.org**, the GMCP package index and the Core page. Used for the
  `Core` rules and the key-case question (O1).
- **Mudlet's packages**: `Client.GUI` is a candidate alias (section 2.5.2). `Client.Media` is kept as Mudlet's file-playback model.

## Appendix G. Limits

| Limit | Value | Where |
|---|---|---|
| Body size, default | 16 384 bytes | Section 2.1.2 |
| Body size, announced maximum | 4 096 to 1 048 576 bytes | Section 2.2.2 |
| Subscription update interval (`rate_ms`) | 100 to 60 000 ms | Section 2.3.1 |
| Epoch (`q`) | below 2^21 | Section 2.3.2.1 |
| Sequence within an epoch | 1 to 2^32 - 1 | Section 2.3.2.1 |
| Resyncs per package | one per second | Section 2.3.2 |
| Package archive | 4 MiB, or lower if the server says | Section 3.3.2 |
| Unpacked package total | 16 MiB, ratio at most 20 | Section 3.3.2 |
| Zstd window | 8 MiB | Section 3.3.2 |
| Files per package | 512 | Section 3.3.2 |
| One script module | 2 MiB | Section 3.3.2 |
| Running packages per connection | 8 | Section 3.3.2 |
| Inline package delivery | 128 KiB | Section 3.3.9 |
| Sound voices | at least 16 | Section 2.6.3 |
| Sound messages | a client MAY drop more than 20 a second | Section 2.6.3 |
| Typing repeat and idle | 10 seconds by default | Section 2.6.2 |
| Textport width, side layout | 60 to 120 columns, default 80 | Section 3.2.13 |
| Textport expanded | at least 80% of the height or width | Section 3.2.13 |
| Textport transition, graphical | 250 to 400 ms | Section 3.2.13 |
| Textport transition, terminal | 150 to 250 ms, four steps | Section 3.2.13 |
| Controls | `F3` (expand), `F4` (screen-off), rebindable | Section 3.2.13 |
| Transitions and states per layout | 64 | Section 3.2.17 |
| Transition duration, `ms` | 0 to 5000 | Section 3.2.17 |
| `steps(n)` | `n` from 1 to 100 | Section 3.2.17 |
| Callback time budget | 50 ms | Section 3.3.12 |
| Timer, minimum | 50 ms | Section 3.3.12 |
| Callback errors before disabling | three in ten seconds | Section 3.3.12 |
| Sound map entries | no fixed limit; each file within section 2.6.3 | Section 2.6.3 |

## Appendix H. Examples

The `examples/` folder in this repository holds reference files that follow the rules
above: a complete package (`examples/package/`), one JSON file per wire message
(`examples/messages/`), and a byte-level handshake and subscription (`examples/wire.md`).
They are examples, not conformance tests (open question O7).

## Appendix I. Glossary

- **Package.** A signed archive (`.gnpk`, or `.wpk`) with a `package.xml` manifest.
- **Layout.** A description of what a screen looks like: frames, widgets and bindings
  (section 3.2.2). A layout is content.
- **Place.** Where the player is: a ship, a console, a room. The game sets places, and
  routes turn them into views (sections 2.3.5 and 3.2.18).
- **View.** A named layout, widget set or panel list that a package offers, with its
  requirements (section 3.2.12).
- **Class.** How a client draws: `graphical`, `cell` or `text` (section 3.2.1).
- **Colour tier.** `mono`, `ansi16`, `ansi256` or `truecolor` (section 3.2.14).
- **Feature set.** A named part of cairn that a client declares, such as `layout` or
  `widgets` (section 3.2.11).
- **Entry point.** A script file in a package, in one language, with the libraries it
  needs (section 3.3.4).
- **Library.** A package that provides a standard library, such as cairn (section 3.3.10).
- **Host ABI.** A client's own interface for libraries. It is outside this specification
  (section 1.1.1).
- **Fallback.** What a widget or view becomes when a client cannot draw it (sections 3.2.5
  and 6.14).
- **Floor.** The view that needs no class and no colour tier, which every package offers
  with a richer view (section 3.2.14).
- **Textport.** The game's text pane. Always drawn (section 3.2.13).
- **Integrity counter, `q`.** The counter that packs epoch and sequence (section 2.3.2.1).
- **View.** A named unit that holds layout alternatives (section 3.3.3).
- **Audience.** Who may use a layout alternative: `all` or one named client (section 3.2.12).
- **Place kind.** The game's name for a kind of place. The specification defines none
  (section 2.3.5).
