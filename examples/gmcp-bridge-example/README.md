# Example: GMCP bridge (LCARS)

The animated LCARS bridge screen of the CMCP 0.2 examples, expressed in GMCP+. The frame is
the TNG frame of the CMCP theme: its elbows, its colour segments, its navigation column and
its alert edge, drawn in `art/bridge-frame.svg` with the same palette.

- `art/bridge-frame.svg`: the frame. Named groups are the anchors. The text is bound by the
  layout, not drawn in the SVG.
- `layouts/bridge-gui.layout.xml`: the immersive screen. It places the viewscreen, the
  navigation, the status text and the textport on the anchors, pulses the alert edge while
  the ship is on alert, and flickers the content area when a hit arrives.
- `layouts/bridge-tui.layout.xml`: the same screen for a terminal, with the contacts and the
  status as a flat list.
- `widgets/catalogue.xml`: the widgets a player can choose from.
- `scripts/js/main.js` and `scripts/lua/main.lua`: the same functions in two languages. They
  listen for new contacts and for hits, and they supply the text and the flags the layout
  binds.

**What the client owns.** The LOG control and the textport's expansion are the client's
(section 6.13), not the package's. The layout only places the textport. Likewise the
screen-off key and the rule that nothing covers the text. The alert pill's colours come from
the client's theme. The layout only supplies the words.

**Gaps this example exposes.** The viewscreen takes its contacts from the view's `reads`
packages, as section 6.18 says, and it has no scene file of its own. The text placed on an
anchor is bound by a function (section 6.2). The motion kinds are the standard effects, and
the transitions use the names of section 6.17.
