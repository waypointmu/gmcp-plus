# Example: sensors console (from the Federation pack)

One console of the Federation example pack of the Evennia test game, written in GMCP+.
The pack has sixteen screens; this example is the sensors screen, because it shows the
live parts: contacts that arrive by subscription, the scan modes, and the animations.

- `package.xml`: subscribes to the contact, long-range and scan data, and to the ship
  status. Declares the view `sensors`, with four alternatives.
- `art/sensors-frame.svg`: the frame. Named groups are the anchors and the alert pill.
- `layouts/sensors-gui.layout.xml`: the immersive console. Widgets sit on the anchors; the
  alert pill pulses while the ship is on alert; a new contact sweeps into the list.
- `layouts/sensors-tui.layout.xml`: the same console for a terminal, with the scan modes as
  tabs. Scan commands are sent with `text="none"`, so the answer arrives as data and nothing
  is printed into the game output (section 5.1).
- `widgets/catalogue.xml`: the contact list, the scan panel and the scan tabs, as separate
  widgets the player can choose.
- `scripts/js/main.js` and `scripts/lua/main.lua`: the same functions in two languages.
  The script listens for contacts that arrive in the subscription, and records them.

The data paths and command names are those of the Federation pack. The art is a placeholder.
The client handles the open and close of the textport and the fading of the other panels
(section 6.13): that is not part of this package.
