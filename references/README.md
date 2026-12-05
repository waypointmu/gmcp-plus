# References

This folder holds the reference specs that the GMCP+ spec cites or depends on.
Only GMCP+ belongs here. Protocols the clients support but GMCP+ does not
define or rely on are out of scope.

## Rules

- Each entry links to a primary source. Where we have read the source, the
  entry says so. Where we have not, the entry is marked **To read**.
- We don't copy third-party spec text into this repository. We link to it,
  quote only short passages with attribution, and record the licence.
- GMCP+ extends GMCP; it does not rename it.

## Specs GMCP+ cites

| Spec | Why GMCP+ cites it | Primary source | Licence | Status |
|---|---|---|---|---|
| **GMCP** (Telnet option 201) | The wire GMCP+ builds on: `IAC SB GMCP <package> <JSON> IAC SE`, `Core.Hello`, `Core.Supports` | [Gammon Forum copy](https://www.gammon.com.au/gmcp), adapted from the defunct mudstandards.org page | CC BY 3.0 AU (per the page) | Read |
| GMCP Core, dated copy | The `Core` module, as a 2014 reference | [Achaea GMCP spec, 2014 PDF](https://www.achaea.com/local/Achaea_GMCP_Spec_20140311.pdf) | Not stated; link only | Read |
| GMCP lineage | Where GMCP came from (ATCP → ATCP2 → GMCP) | [TinTin++ GMCP page](https://tintin.sourceforge.io/protocols/gmcp/) | Not stated; link only | Read |

## Mudlet packages GMCP+ may alias

These are not GMCP+ specs. They are Mudlet's `Client.*` packages, which GMCP+
may accept as aliases. Each one is cited only if the spec adopts it.

| Package | Source | Status |
|---|---|---|
| `Client.GUI` (auto-install after login) | [MUME GMCP client page](https://www.mume.org/help/gmcp_client), [MUME GMCP core](https://mume.org/help/gmcp_core) | Read |
| `Client.Media` (MCMP) | Mudlet's wiki standard | To read, if the spec adopts it |

## Internal history

CMCP 0.2 was an internal precursor, built as a proof of concept and never
deployed. GMCP+ takes lessons from it, not its wire packages. It is not an
external reference.
