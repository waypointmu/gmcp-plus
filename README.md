# GMCP+

GMCP+ is an open, vendor-neutral extension of GMCP (Telnet option 201) for text
worlds: MUDs, MUSHes, MUXes and MOOs. It keeps the GMCP wire and adds the
pieces GMCP leaves open: a declarative presentation layout, package
manifests with signatures and sandboxes, subscriptions, and a command
catalogue.

**Status: draft. Nothing here is final.** The spec is being written in this
repository; the sections in [SPEC.md](SPEC.md) are placeholders until they are
written and reviewed.

## Layers

| Layer | What it is | Where |
|---|---|---|
| GMCP 1.0 wire | Telnet option 201, `IAC SB GMCP <package> <JSON> IAC SE`, `Core.Hello`, `Core.Supports` | Unchanged; the GMCP+ base |
| GNext packages | New packages on top of the wire, under the `GNext.` namespace: `GNext.Core` (handshake and feature list), `GNext.Cmd`, `GNext.Subscribe`, `GNext.Layout` and others | This repository |
| Packages | A signed archive with a `package.xml` manifest, one or more entry points (Lua, JavaScript) and terminal-capability variants | This repository |
| Libraries | Reference implementations clients can ship, for example a standard Lua and JavaScript presentation library | Outside the spec |

A client that does not understand GNext ignores its packages, as GMCP
requires for any unknown package. Old clients keep playing.

## Credits

GMCP+ builds on work by the MUD community, including ATCP, MSDP, GMCP,
Mudlet's packages, MCMP and others. The lineage and the sources we checked
are in [references/README.md](references/README.md) and
[references/sources.md](references/sources.md).

## Licence

MIT. See [LICENSE](LICENSE).
