# References and credits

GMCP+ builds on protocols and conventions made by other people. This folder
records where each one came from, what GMCP+ takes from it, and the source we
checked.

## Rules for this folder

- Every entry cites a primary source. Where we could not check the source
  yet, the entry says so in the **Status** column.
- A protocol we only extend keeps its own name. We don't rename or redefine it.
- Anything GMCP+ takes as text, a name or a structure is credited in the
  spec section that uses it, and listed in [sources.md](sources.md).
- Corrections are welcome: open an issue on this repository.

## Lineage

| Work | Who | What GMCP+ takes | Entry |
|---|---|---|---|
| Telnet option 200 / ATCP | Achaea / Iron Realms; first implemented in cMUD (2008) | The idea of out-of-band game data on a Telnet option | [sources.md](sources.md#atcp) |
| MSDP | Mud Server Data Protocol (2009) | Typed variables, arrays and tables; the MSDP-over-GMCP convention (MoG) | [sources.md](sources.md#msdp) |
| GMCP, Telnet option 201 | Iron Realms Entertainment, via the mudstandards.org effort (2010); the ATCP2 draft was renamed GMCP | The wire: `IAC SB GMCP <package> <JSON> IAC SE`, `Core.Hello`, `Core.Supports` | [sources.md](sources.md#gmcp) |
| Mudlet packages and `Client.GUI` | Mudlet developers | `Client.GUI` auto-install convention, `.mpackage` packaging idea | [sources.md](sources.md#mudlet) |
| MCMP (`Client.Media`) | Mudlet developers, from MSP | Media events (sound, music, video) advertised with `Core.Supports` | [sources.md](sources.md#mcmp) |
| MCP 2.1 | MOO/MUCK community | Prior art for out-of-band framing and multiline values; not used on the wire | [sources.md](sources.md#mcp-21) |
| Pueblo, MXP | Chaco Communications; Zugg | Prior art for in-band markup; the fallback story for old clients | [sources.md](sources.md#markup) |
| CMCP 0.2 | WaypointMU (formerly internal) | The first edition of the CMCP wire, built for CobraMUSH with `Cobra.*` packages. GNext does not use `Cobra.*`; `cmcp-0.2` keeps them only so CobraMUSH still works | this repository's history |
| CobraMUSH | CobraMUSH project | The first server to run CMCP 0.2. It is a reference server, not the origin of GMCP or any GMCP package name | [sources.md](sources.md#cobramush) |

## What is not credited yet

Several details came from secondary sources or from our own notes and are not
checked against a primary source. They stay out of the normative spec until
they are checked.
