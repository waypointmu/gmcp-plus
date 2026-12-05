# GMCP+ examples

Reference files for the GMCP+ 1.0 draft. They show the shapes the specification
describes. They are examples, not a conformance suite (open question O7).

- `package/` is a complete package: `package.xml`, layouts, scripts and art. It is a
  `.gnpk` archive once its folder is packed (section 7.1).
- `messages/` holds one JSON file per wire message, with the field values from the
  specification.

Each XML file is well-formed. Each JSON file parses. The package follows the rules of
sections 6 and 7.
