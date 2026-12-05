# Example: helm console

A complete package for the helm station of a starship, based on the helm screen of
the CMCP 0.2 example pack. It shows every rule of sections 6 and 7 in one place:

- `package.xml`: one view, `helm`, with four alternatives (a graphical layout, a terminal
  layout, a widget set, and a floor).
- `art/helm-frame.svg`: the LCARS frame. Its named groups are the anchors.
- `layouts/helm-gui.layout.xml`: places the widgets on the anchors and recolours the frame
  from script.
- `layouts/helm-tui.layout.xml`: the same station for a terminal, with colour and width
  variants.
- `widgets/catalogue.xml`: the widgets a player can choose from. A player who wants a
  readout and a contact list, and not the viewscreen, chooses only those.
- `scripts/js/main.js` and `scripts/lua/main.lua`: the same functions in two languages.
  The client runs whichever it supports (section 7.4).

The data paths are those of the CMCP helm screen: `@Space.Nav:...`, `@Space.Contacts:...`
and `@Space.Damage.Stat:...`. The commands are the helm commands of that pack. The art is a
placeholder drawing. The real art is a separate task.

When a player mans the helm, the context is pushed with the `helm` view, and the client
offers the immersive layout or the widgets (sections 4.5 and 6.16).
