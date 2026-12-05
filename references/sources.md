# Sources

Each entry gives the source, what we used it for, and its status.
**Verified** means we read the page. **Unverified** means we did not read it
and the claim must be checked before it enters the spec.

## ATCP

- Source: TinTin++ GMCP page, history section: https://tintin.sourceforge.io/protocols/gmcp/
- Used for: ATCP on Telnet option 200, implemented by cMUD in 2008, plain text only.
- Status: **Verified** (the TinTin++ page).

## MSDP

- Source: TinTin++ GMCP page, history section: https://tintin.sourceforge.io/protocols/gmcp/
- Used for: MSDP's typed variables, and the MoG convention of carrying MSDP
  commands inside GMCP packages.
- Status: **Verified** for the history (2009). **Unverified** for the MoG
  details; they come from the TinTin++ page and need checking against its
  own docs.

## GMCP

- Source: TinTin++ GMCP page, history section: https://tintin.sourceforge.io/protocols/gmcp/
- Used for: the lineage ATCP → MSDP → ATCP2 (IRE, 2010, under mudstandards.org)
  → GMCP, telnet option 201.
- Status: **Verified** for the lineage. **Unverified** for the exact wire
  rules; we take them from the GMCP reference text, which still needs to be
  added here with its own link.

## Mudlet

- `Client.GUI`: MUME's GMCP client page, which says the server sends
  `Client.GUI` after login with a default Mudlet package:
  https://www.mume.org/help/gmcp_client
  Status: **Verified**.
- Mudlet's GMCP extensions manual: https://wiki.mudlet.org/w/Manual:GMCP_Extensions
  Status: **Unverified** (not read yet).
- Mudlet's user-interface manual, Base UI in Mudlet 5.0 and later:
  https://wiki.mudlet.org/w/Manual:Mudlet_User_Interface
  Status: **Unverified** (seen in search results only).
- Mudlet 4.17.1 changelog (Client.GUI fixes):
  https://www.softpedia.com/progChangelog/Mudlet-Changelog-123238.html
  Status: **Unverified** (a secondary site).
- Mudlet's source: https://github.com/Mudlet/Mudlet
  Status: **Verified** as the project page only.

## MCMP (Client.Media)

- Mudlet's wiki standard: https://cnwiki.mudlet.org/w/Standards:MUD_Client_Media_Protocol
  Status: **Unverified** (not fetched; the summary came from a search result).
- Sip client, which lists `Client.Media`: https://github.com/bozimmerman/Sip
  Status: **Unverified**.

## MCP 2.1

- Source: https://www.moo.mud.org/mcp/mcp2.html
  Status: **Unverified** (the page would not load when we tried; the summary
  came from a Gemini chat, which we don't treat as a source).

## Markup

- Pueblo, MXP: no primary source checked yet. Status: **Unverified**.

## CobraMUSH

- CobraMUSH is the first server to run CMCP 0.2, using the `Cobra.*` packages.
  It did not create GMCP, MSDP, or any GMCP package name in the lineage above.
  Status: **Unverified**; we need its own link and license terms.
