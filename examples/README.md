# GMCP+ examples

Reference files for the GMCP+ 1.0 draft. They show the shapes the specification
describes. They are examples, not a conformance suite (open question O7).

- `package/` is a complete package: `package.xml`, layouts, scripts and art. It is a
  `.gnpk` archive once its folder is packed (section 7.1).
- `package/layouts/console-gui.layout.xml` and `console-tui.layout.xml` are the same
  screen for a graphical client and a terminal client. The terminal layout adds colour and
  width variants (sections 6.12 and 6.14).
- A context names its view by logical name, `"view": "console"`. The package offers
  `console-gui` and `console-tui` under that name, and the client picks the one that matches
  its capabilities (section 6.14). The server never needs to know which one.
- `messages/` holds one `.gmcp` file per wire message. Each file is the exact body that
  goes between `IAC SB 201` and `IAC SE`: the package name, one space, then the JSON
  (section 2.2). The package name is text, not a JSON key.

Each XML file is well-formed. Each `.gmcp` payload parses as JSON after its package name. The package follows the rules of
sections 6 and 7.
