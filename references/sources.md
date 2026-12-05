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

## GMCP lineage: TinTin++ page

- URL: https://tintin.sourceforge.io/protocols/gmcp/
- Read: yes.
- Confirmed: ATCP on Telnet 200, implemented by cMUD in 2008; MSDP in 2009;
  IRE's ATCP2 on Telnet 201, later renamed GMCP; mudstandards.org defunct in 2011.

## Client.GUI: MUME

- URLs: https://www.mume.org/help/gmcp_client and https://mume.org/help/gmcp_core
- Read: yes.
- Confirmed: the server sends `Client.GUI` after a successful login, with a
  default Mudlet package. The GMCP client page points to Mudlet's manual and to
  MUME's GUI source.
- Note: we have not read Mudlet's own GMCP manual yet. The spec's section on
  Mudlet's `Client.*` packages should wait for it.

## Client.Media (MCMP)

- Status: **To read.** Only needed if the spec adopts it as an alias.
