# References

This folder holds the reference specs for the protocols GMCP+ builds on or
supports. It does not hold specs for protocols GMCP+ does not implement.

## Rules

- Each entry links to a primary source. Where we have read the source, the
  entry says so. Where we have not, the entry is marked **To read**.
- We don't copy third-party spec text into this repository. We link to it,
  quote only short passages with attribution, and record the licence.
- A protocol keeps its own name. GMCP+ extends GMCP; it does not rename it.

## What GMCP+ supports, and the spec for each

| Protocol | Role in GMCP+ | Primary spec | Licence | Status |
|---|---|---|---|---|
| **GMCP** (Telnet option 201) | The wire: `IAC SB GMCP <package> <JSON> IAC SE`, `Core.Hello`, `Core.Supports` | [Gammon Forum copy](https://www.gammon.com.au/gmcp), adapted from the defunct mudstandards.org page | CC BY 3.0 AU (per the page) | Read |
| GMCP, dated copy | Core module and an IRE package list (2014) | [Achaea GMCP spec, 2014 PDF](https://www.achaea.com/local/Achaea_GMCP_Spec_20140311.pdf) | Not stated; link only | Read |
| GMCP history | Lineage ATCP → ATCP2 → GMCP | [TinTin++ GMCP page](https://tintin.sourceforge.io/protocols/gmcp/) | Not stated; link only | Read |
| **MSDP** (Telnet option 69) | Typed variables, arrays and tables; MSDP over GMCP | [Last Outpost MSDP](https://www.last-outpost.com/LO/protocols/mh/p/msdp.html) | Not stated; link only | Read |
| **MXP** | Markup for links, sounds and media. The engine decodes it | [Zugg Software MXP spec](https://zuggsoft.com/zmud/mxp.htm) | Copyright removed from v0.1 (per the spec) | Read |
| MXP design notes | Parser design and the open/secure model | [Gammon design notes](https://gammon.com.au/mushclient/mxp.htm) | Public domain (per the page) | Read |
| **Pueblo** | In-band markup. The engine decodes it | [uecasm/pueblo](https://github.com/uecasm/pueblo), the open-source continuation | To check | **To read**: find the protocol spec in the repository |
| **ATCP** (Telnet option 200) | The decoder reads it; GMCP replaced it | [TinTin++ GMCP page](https://tintin.sourceforge.io/protocols/gmcp/), history section | Not stated; link only | Read (history only) |
| `Client.GUI` | Mudlet's convention for auto-installing a UI package after login. The engine handles it | [MUME GMCP client page](https://www.mume.org/help/gmcp_client), [MUME GMCP core](https://mume.org/help/gmcp_core) | Not stated; link only | Read |

## Not supported, so not referenced here

- **MCP 2.1.** Not implemented. The code's `mcp` matches are CMCP, our own
  internal precursor, not MCP.
- **MCMP (`Client.Media`).** Not implemented yet. If we add it, its spec goes
  here first.
- **Mudlet Base UI and `.mpackage` internals.** Not implemented. Mudlet's own
  manuals are the reference if we ever do.

## Internal history

CMCP 0.2 was an internal precursor, built as a proof of concept and never
deployed. GMCP+ takes lessons from it, not its wire packages. It is not an
external reference.
