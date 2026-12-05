# Source notes

Notes on the sources in [README.md](README.md). Each entry records what we read
and what we confirmed in it.

## GMCP: Gammon Forum copy

- URL: https://www.gammon.com.au/gmcp
- Read: yes (text extracted and checked).
- Confirmed: the page says it was adapted from the standard documented at the
  now-defunct mudstandards.org domain. It credits the original post by Mike
  Potter (Zugg) and comments by Nick Gammon. Its examples include `Core.Hello`
  and `Core.Supports.Set`.
- Licence: Creative Commons Attribution 3.0 Australia, per the page. We link to
  it and quote only short passages, with credit.
- Note: the page says the ATCP protocol number was 200, and that GMCP uses 201.

## GMCP: Achaea spec, 2014

- URL: https://www.achaea.com/local/Achaea_GMCP_Spec_20140311.pdf
- Read: yes (PDF text extracted).
- Confirmed: a module-support section, with module and message names that are
  not case-sensitive, and JSON key names that are case-sensitive. It describes
  IRE-specific packages, which GMCP+ does not implement.
- Licence: not stated in the document. Link only; do not copy.

## GMCP history: TinTin++ page

- URL: https://tintin.sourceforge.io/protocols/gmcp/
- Read: yes.
- Confirmed: ATCP on Telnet 200, implemented by cMUD in 2008; MSDP in 2009;
  IRE's ATCP2 on Telnet 201, later renamed GMCP; mudstandards.org defunct in 2011.

## MSDP: Last Outpost

- URL: https://www.last-outpost.com/LO/protocols/mh/p/msdp.html
- Read: yes.
- Confirmed: MSDP is Telnet option 69. It is negotiated like any other Telnet
  option. The `LIST` command can be used by either side and should typically
  come from the client. Configurable variables are optional.
- Licence: not stated. Link only.

## MXP: Zugg Software spec

- URL: https://zuggsoft.com/zmud/mxp.htm
- Read: yes (text extracted).
- Confirmed: the spec says "The copyright for the MXP protocol has been removed
  by Zugg Software as of MXP version 0.1", and that any client or server may
  use and extend it. Zugg Software still coordinates the documentation.
- Licence: copyright removed, per the spec. We still link rather than copy.

## MXP design notes: Nick Gammon

- URL: https://gammon.com.au/mushclient/mxp.htm
- Read: yes.
- Confirmed: the page says it is in the public domain and not copyright.
- Licence: public domain, per the page.

## MXP spec clarification thread

- URL: https://gammon.com.au/forum/threads/6247.html
- Read: yes (text extracted). It is a forum thread about where parsing begins,
  not a spec. Use it only as a note on open questions.

## Pueblo

- URL: https://github.com/uecasm/pueblo
- Read: the repository landing page only. The description says it is the Pueblo
  MUD client, originally developed by Chaco Communications, and continued as
  open source.
- Status: **To read.** We have not yet found the protocol spec itself. The
  repository or its documentation should have it; check before we rely on it.

## Client.GUI: MUME

- URLs: https://www.mume.org/help/gmcp_client and https://mume.org/help/gmcp_core
- Read: yes.
- Confirmed: the server sends `Client.GUI` after a successful login, with a
  default Mudlet package. The GMCP client page points to Mudlet's manual and to
  MUME's GUI source.
- Note: we have not read Mudlet's own GMCP manual yet. That is the primary
  source for Mudlet's behaviour, and the spec's section on how Mudlet reads
  GMCP should wait for it.
