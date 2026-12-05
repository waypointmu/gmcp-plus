# GMCP+ 1.0: the package

This document defines what a package is: its trust and security, its permissions, its archive
and manifest, its presentation (layouts, routes, looks and animation), and its scripts. The
wire is in SPEC.2.PROTOCOL.md. Its sections are numbered 3.x. A reference to another document starts with that document's number (SPEC.md is 1, SPEC.2.PROTOCOL.md is 2).

Trust and security come first (section 3.1). A client decides whether a package may run before
it reads anything else, so they are read first.

---

## 3.1 Trust and security

### 3.1.1 Threats

The main threats are a hostile game sending code, a hostile package taking over the
client, a package reading the player's files, and a server flooding the client.

### 3.1.2 Rules

- No executable content arrives in a message. The only code a client runs is
  script entry points in verified packages (section 3.3).
- A client MUST NOT accept bytecode, native code, shaders, WebAssembly, or any
  plugin, from any source.
- A script runs with only the rights the player has granted. Anything beyond the
  sandbox is requested once, with a reason.
- Packages stay in their sandbox. A package MUST NOT change another package's
  state, or the client's own settings, except through an API it was granted.
- Inputs from the server are validated. A client MUST enforce the limits in
  sections 2.1.2 and 3.3.2, and MUST drop a message it cannot parse.

### 3.1.3 Permissions

A package declares the permissions it needs in its manifest, as `<permission name reason>`.
The host presents them at install, with their reasons, and the player grants or refuses.
This is the install prompt of an app store. A permission is never granted silently.

- A **world** package may ask for `World` reach. It may ask for `Outside` permissions that
  it declares, asked on first use rather than at install. It MUST NOT declare `Client` reach.
- A **global** package declares its `Client` and `Outside` reach in its manifest. The host
  approves them in one prompt at install.

**Permission names.** The vocabulary the package format uses. A host MUST refuse a name it
does not define.

| Name | Grants |
|---|---|
| `net:<host>` | HTTP and WebSocket to that host. |
| `fs:read:<dir>` | Read a folder the player picks. |
| `fs:write:<dir>` | Write a folder the player picks. |
| `notify` | Desktop notifications. |
| `media` | Play sound. |
| `process` | Start a process. |
| `ui:menu` | Add menu items for the package's own world. |
| `ui:commands` | Add commands to the client. Global packages only. |
| `ui:client` | Client-level interface. Global packages only. |
| `worlds:all` | See other worlds. Global packages only. |

**Rules (normative).**

1. A host MUST show each permission with its reason, and MUST NOT grant more than was
   declared.
2. A world package that declares a `Client` reach permission is refused at install.
3. A grant is remembered per package and per signing key. The player can revoke it.
4. The package format defines the declaration and the request. How well a host enforces a
   grant is the host's responsibility. A host that claims `sandbox` (section 2.2.2) enforces
   what its sandbox can express.

### 3.1.4 Refused: web views

A server MUST NOT open a web view in the client, and no GMCP+ message carries a URL
that a client opens as a page. `Webview.Open` is refused, including its request
headers, which can carry credentials.

### 3.1.5 Hostile content

A client MUST treat a server's text, names and hints as text. A layout MUST NOT
be able to make a client run a command the player has not seen, if the verb is
mutating (section 2.4.2).

---

### 3.1.6 Trust and attestation

This section defines how a client decides whether a package may run code, and who may
say so. It defines the rules and the formats. It does not name the people or keys that
hold trust. Those are a matter for the trust programme, and they are set outside this
specification.

**Terms.**

- **Root.** A key a client has embedded. It signs intermediates and nothing else. Its
  holders keep it offline. For now the owners hold the root and sign packages and
  intermediates directly; the intermediate level is for when trust is delegated.
- **Intermediate.** A key the root has signed for a scope. It signs packages and
  attestations, and only within its scope.
- **Scope.** The package ids the intermediate may sign (a namespace such as `fspace-*`, or
  one publisher's ids), the attestations it may make, and an expiry.
- **Attestation.** A signed statement about a package. Two kinds are defined: `scanned`
  (the package passed the scanner, section 3.3.15, at a named scanner version) and `audited`
  (a named reviewer read the package and signed it).

**Trust states (normative).** A client decides the state of each script entry before it
runs it:

| State | Condition | Behaviour |
|---|---|---|
| **Trusted** | The package has a valid `audited` attestation in scope, or a valid `scanned` attestation, **and** the client claims the `sandbox` capability (section 2.2.2) | Runs without a prompt. |
| **Scanned, unjailed** | A valid `scanned` attestation, and the client does not claim `sandbox` | Runs only after the player's consent. This is the default for such a client, and the player can change it on the client. The consent is kept per package and signing key (section 3.1.3). |
| **Unscanned** | No valid attestation | Runs no code. Layouts and fallbacks only. |

**Rules (normative).**

1. **The sandbox is never lifted.** An `audited` package is not less sandboxed than any
   other. Attestations decide whether the player is asked, not what the code may do.
2. **Scope is enforced.** An intermediate's signature counts only for packages in its
   scope and only for the attestations it may make. Anything outside the scope fails the
   chain, however valid its signature.
3. **A chain is checked in full.** A client verifies root, then intermediate, then
   attestation, then package. A failure at any step is a failure of the whole package.
4. **Attestations name their scanner.** A `scanned` attestation carries the scanner's
   version. A client that sets a minimum scanner version refuses older attestations.
5. **Expiry.** An intermediate, or an attestation with an expiry, that has passed is not
   valid. The package then falls back to the next state below it.
6. **Revocation.** The revocation list of section 3.3.6 applies to intermediates and to
   attestation keys, as it applies to publisher keys.
7. **Rotation.** An intermediate is replaced by a new one signed by the root, in the same
   way as a publisher key (section 3.3.6). An intermediate that is retired or compromised is
   revoked, and attestations it made after the revocation are not valid.
8. **Only the root is embedded.** A client embeds the roots it trusts and nothing else. The
   roots a client embeds are the only keys it trusts without a chain.
9. **Trust comes from the client that runs the code.** A client that does not enforce the
   sandbox cannot make a package trusted in the sense of the first row. Only the
   consent row applies to it.

**Scanner.** The scanner is distributed with the trust programme. Its rules are the ones
of section 3.3.15, and its test cases are the escape tests of the conformance suite (open
question O7). A scanner pass is evidence of the rules, not a proof of the sandbox, so the
runtime sandbox is still required for the first row.

---

---

## 3.2 Presentation (`GNext.Layout`)

### 3.2.1 Presentation classes

A client draws a layout in one of three classes. A client advertises the classes
it can draw in `GNext.Core.Client.classes`.

| Class | Surface |
|---|---|
| `graphical` | Pixels. Vector and raster images allowed. |
| `cell` | A character grid. Colour depth from `color`. |
| `text` | Lines of text. Panels are drawn as lists. |

A client MUST draw at least one class it advertises. A layout that offers no
variant for the client's classes is handled by section 3.2.5.

### 3.2.2 The layout document

A layout is an XML document, `<layout>`, with a `format` number, an `id`, a
`version` (semver), optional `<tokens>` (design values), and one or more
`<screen>` elements. The normative grammar is the XSD published with this
specification (open question O4). Until it is published, the examples here define
the grammar.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<layout format="1" id="example-main" version="1.0.0">
  <tokens>
    <token name="color.accent" value="#ff9900"/>
  </tokens>
  <screen id="main" title="Main">
    <vbox gap="1c">
      <bar id="hp" value="{@Char.Vitals:hp}" max="{@Char.Vitals:maxhp}" label="Hit points"/>
      <textport id="text"/>
    </vbox>
  </screen>
</layout>
```

The XML rules are:

| Form | Meaning |
|---|---|
| `<widget ...>` | A node. The element name is a widget from the vocabulary (section 3.2.4). |
| An attribute without braces | A literal property value. |
| An attribute in braces, `{@Package.Name:field}` | A bound property. A data path, re-evaluated when its value changes. A bound property overrides a literal of the same name. |
| `<vbox>`, `<hbox>`, `<grid>`, `<stack>` | Containers. They lay out their children in that direction. |
| `weight`, `size`, `gap`, `pad`, `order` | Layout hints (see Units below). `order` is the position among siblings. |
| `fallback="a b"` | Ordered widget names to try if the client does not draw the widget (section 3.2.5). |
| `show-if="{@path}"` | Shown while the bound value is `true`. |
| `accessible-name` | The accessible name of the node. |
| `id` | The identifier of the node. Required when the node is bound, addressed by an action, or used as a frame id (section 3.2.9). |
| `<on event="click" cmd="verb" args='{...}'/>` | An action child (section 3.2.6). |
| `<art src="art/x.svg">` | An SVG file of the package. Its named groups are anchors (below). |
| `anchor="group-id"` | Places the node over the named group of the layout's `<art>`. The node takes that group's bounds. |
| `<svg-part ref="group-id" fill="{fn:name}"/>` | Recolours a named group of the `<art>` from script. |
| `<animate ref="id" effect="name" when="{fn:name}" period="ms"/>` | Plays a standard effect on a node or an anchored group while the function returns `true`. Section 3.2.17. |
| `<when>` and `<variant>` | Device switches (section 3.2.12). |

A layout may place its nodes on an SVG drawing. The drawing is a file of the package
(section 3.3.1). Each named group in it is an **anchor**. `<art>` names the file, and a node
with `anchor="group-id"` takes that group's bounds. A `<svg-part>` recolours a group from
script, through a function, with the same rules as a bound value. A client that cannot
draw SVG uses the fallback of the node (section 3.2.5), or places the node by its own grid.

**Animation.** `<animate>` plays one of the standard effects while its condition holds.
The standard effects are the kinds a theme may name: `sweep`, `pulse`, `blink`, `scan`,
`shimmer` and `flicker`. A client implements each kind itself, and an effect the client
does not implement is not drawn. The condition is a function, as for a bound value. The
`period` is in milliseconds. Under reduced motion an effect is drawn at four times its
period, and `flicker`, `blink` and `scan` are drawn static (section 3.2.17, rule 1). A package cannot add an effect kind. A custom effect is made from script,
through the `cairn.anim` calls (section 3.2.17). Transitions and states are declared in the
same layout (section 3.2.17).

A layout reads game state in two ways only:

- **A data path**, written `{@Package.Name:field}`. The client reads the value and
  re-evaluates it when it changes. The path is the only form a layout uses for a plain
  value.
- **A function**, written `{fn:name}`. The name refers to a function the package's
  script defines (section 3.3.4). The client calls it with the current data, and uses the
  value it returns. A function is how a layout expresses a condition or a calculation,
  such as a colour that changes when a value is low. An attribute may name only one
  function. A function that is missing leaves the attribute unset, and the client
  reports it (section 3.3.11).

A layout contains no expression language (open question O6, closed).

A screen's children may be nodes directly. The outermost container is optional, and in a widget set (section 3.2.12) it is omitted.

**Every screen MUST contain exactly one `textport` node.** The textport is the
player's own text pane, and a client MUST draw it on every screen.

**Units.** `size`, `gap` and `pad` are abstract. On a graphical client, one unit
is one pixel on a 1200-unit-wide base layout, scaled to the window. On a cell
client, one unit is one eighth of a cell width and one sixteenth of a cell height.

### 3.2.3 Variants

A variant is a `<variant>` element inside a node, or a separate layout view for a
class (section 3.3.3). It has the same `id` as the node it replaces, and a `class`
attribute. The client chooses the variant that matches its classes (section 3.2.12).

- **One layout, several classes.** The same document works for each class; the
  client maps the widgets it has.
- **Separate layouts.** Where a class needs a different arrangement (a `cell`
  screen cannot hold a large graphic), the package provides a separate layout view
  for that class, with the same screen ids.

### 3.2.4 The core widget vocabulary, version 1

These widgets are core. Every client that draws a class MUST draw them for that
class.

| Widget | Shows | Key props | Events |
|---|---|---|---|
| `textport` | The player's text pane. | none | none |
| `label` | Text. | `text` | none |
| `bar` | One value against a maximum. | `value`*, `max`, `label` | none |
| `gauge` | A round gauge. | `value`*, `max`, `label` | none |
| `graph` | A rolling history. | `value`*, `min`, `max`, `samples` | none |
| `list` | Rows. | `rows`*, `selectable` | `select` |
| `table` | Columns and rows. | `rows`*, `columns`*, `selectable` | `select` |
| `button` | A button. | `text`*, `enabled` | `click` |
| `toggle` | On or off. | `text`*, `value`* | `change` |
| `slider` | A number in a range. | `value`*, `min`, `max`, `step` | `change` |
| `log` | A scrolling log of lines. | `rows`*, `max` | `select` |

`*` is required, as a literal or a bound value. A widget that a client does not
draw falls back as section 3.2.5 says.

Optional widgets, which a client MAY draw and MUST list in `GNext.Core.Client.widgets`
if it does: `joystick` (two axes and a throttle), `radar` (contacts around a
point), `lights`, `viewscreen` (a forward view of the contacts in a place, section 3.2.18).
Packages that depend on an optional widget MUST give it a fallback.

**Game-specific widgets are not part of this vocabulary.** A package that needs
one defines it in its own package, under a name in its own namespace, and gives
it a fallback to core widgets.

### 3.2.5 Fallbacks

For a node whose `widget` the client does not draw, the client tries each name
in `fallback` in order, with the same `props` and `bind`. If none is drawn, the
node is replaced by its text rendering: a `label` with the node's `label` text,
or nothing if it has none. A client MUST NOT fail a layout because a widget is
missing.

### 3.2.6 Actions

An `on` action is one of:

- `cmd {verb, args}`: send a `GNext.Cmd`. The client MUST show the player what
  is sent if the verb is mutating (section 2.4.2).
- `set {path, to}`: set a value in the client's own UI state.
- `sound {cue}`: play a sound, if the client plays sounds.

A widget emits an event. It does not send a command by itself. The node's `on`
decides what happens, so the layout stays in control of which verbs a widget can
reach.

### 3.2.7 Keyboard operation

A client MUST let the player operate every control of a layout from the keyboard.
A widget's `key` property names the letter that selects it.

### 3.2.8 Panel lists

Some clients will not draw a layout, and some players want only panels. A package
MAY offer a **panel list** alongside its layout: an ordered list of panels, each
with a `title` and a data `bind`, drawn as plain lists or text.

```xml
<panels>
  <panel id="vitals" title="Vitals" bind="Char.Vitals"/>
  <panel id="contacts" title="Contacts" bind="Char.Contacts"/>
</panels>
```

A client MAY replace a package's panels with its own predefined panels. The
player chooses them in the client's settings. The package's panel list is the
default. A client MUST NOT reorder or hide panels without the player choosing it.

Panels are drawn as frames (section 3.2.9) when the client supports frames. A
client without frames draws the panel list as plain text, as described in
section 3.2.1.

### 3.2.9 Frames: paneling (adopted from Mudstd.Frame)

Frames are the windows of a layout. GMCP+ adopts the `Mudstd.Frame` package
(see the [Frame page](https://mudstandards.org/gmcp/mudstandards_frame)) as its
paneling mechanism, with these changes:

1. **Names.** Messages use TitleCase under `GNext.Frame.*`, per section 2.1.4. The
   field names and value sets are unchanged, so a client that implements
   `Mudstd.Frame` already knows most of them.
2. **Content kinds.** `terminal` and `image` only. `webview` is removed. A web
   view would need its own specification, with a permission the player grants,
   and no server-supplied headers (section 3.1).
3. **Aliases.** A client MAY accept the `mudstd.frame.*` names as aliases of the
   `GNext.Frame.*` messages with the same fields.

**Negotiation.** A client sends `GNext.Frame.Support` after the handshake, or
when the server asks, listing the frame types and content kinds it can draw:

```json
GNext.Frame.Support {"type": ["external", "docked", "floating", "child", "tab"],
                     "content": ["terminal", "image"]}
```

**Opening and closing.** The server sends `GNext.Frame.Open {id, type, content,
align?, label?, parent?, sizeValue?, sizeUnit?, details?}`. `type` is one of:

| Type | Meaning |
|---|---|
| `external` | A window outside the main area. Opening it does not resize the main area. |
| `docked` | Docked to a side (`align`: `top`, `bottom`, `left`, `right`). Reduces the main area. |
| `floating` | A window above the main area. |
| `child` | A region split off from its `parent` frame. |
| `tab` | An alternative to the `parent` frame, shown as a tab. |

`sizeUnit` is `c` (characters), `px` (pixels) or `%`. `details` carries optional
`background`, `opacity`, `scrolling`, `resizeable`, `closeable` and `label`. A
client MAY ignore any detail it does not implement.

`GNext.Frame.Close {id}` asks the client to close a frame.

**Content.** `GNext.Frame.Terminal {id, ansi, clear?}` writes text to a
`terminal` frame. `GNext.Frame.Image {id, image}` sets the image of an `image`
frame, as an `https` URL or an inline `base64:` value.

**Events from the client.**

| Event | Sent when |
|---|---|
| `GNext.Frame.Opened {id, sizeChar, sizePixel?}` | A frame opens or reopens. Gives the server the frame size. |
| `GNext.Frame.Closed {id, reason}` | A frame closes. `reason` is `system` or `user`. |
| `GNext.Frame.Resized {id, sizeChar, sizePixel?}` | The size changes by a whole character cell. Sent after a resize finishes, not during it. |

**Relation to layouts.** A layout region that needs a window is realised as a
frame with the same `id`. A layout does not need frames: a client without frames
draws the same regions inline, or as a panel list (section 3.2.8).

**Fallback.** A client that cannot draw a frame type falls back to `tab` of the
main area, or drops the frame. Either way the main text pane stays complete. A
server MUST NOT send information only to a frame that the main text does not
also carry. Frames are for presentation, not for information the player needs.

**Security.** Frames do not change the rules of section 3.1. A `terminal` frame is
text, and its ANSI is limited to the client's colour depth. An `image` URL is
fetched only under section 3.3.9, and a client MUST NOT send credentials with it.

---

### 3.2.10 The standard library (cairn)

Packages written against GMCP+ need a common set of presentation functions. For
interoperability, the suggested set is the **cairn** library, in the way the C
standard library is the common library for C programs. cairn is a suggestion. A
client is not required to use it.

- **Interface.** cairn's modules are specified by version: the core widget
  vocabulary (section 3.2.4), the frame and panel calls (sections 3.2.8 and 3.2.9), and
  the helpers a package needs to draw a layout. A cairn version fixes the names,
  arguments and behaviour of every module it contains.
- **Suggested use.** We suggest that every client use cairn. Clients that use it,
  and ports of it, behave the same way, so packages work across them.
- **Porting.** A client on any platform SHOULD port cairn's interface to its own
  drawing code, so that packages behave the same across clients. A port keeps the
  module names, arguments and behaviour of the interface version. It draws each
  widget with the platform's own code. Ports differ in how they draw, not in what
  they do.
- **Host ABI.** A port binds to that client's own host ABI (section 3.3.10), the
  client's internal interface for libraries. A port declares the ABI version it was
  built against, and the client resolves it as in section 3.3.10. A client's ABI is its
  own.
- **Stubs.** Every name in cairn's interface MUST exist in every implementation, with the
  same arguments, so a package never fails on a missing name. A port that does not
  implement a name provides a stub for it. A stub is one of two kinds:
  1. **Raising stubs.** A call that returns a value, or that changes state a package
     reads back, raises `UNSUPPORTED`. The error carries `code` (`"UNSUPPORTED"`), `name`
     (the cairn name) and `feature` (the feature set, section 3.2.11). A package may catch
     it. An uncaught one stops that callback only, and is logged under section 3.3.12.
  2. **Degrading stubs.** A call for a visual effect, such as an animation or a sound cue,
     does nothing and returns a no-op handle. The node shows its end state at once
     (section 3.2.17), and the client reports the stub under section 3.3.11 with reason
     `not_implemented`.
  Which kind a name is, is fixed by cairn's version, and is listed with it. A port with any
  raising stub in a feature set does not claim that feature set (section 3.2.11).
- **Requirement on a client.** A client is not required to provide cairn. A client
  that claims a feature set (section 3.2.11) MUST implement that feature set's
  interface as this section specifies, whatever library it uses. A client that does
  not claim a feature set MUST still meet section 3.2.5 (fallbacks) and report every
  widget it cannot draw (section 3.3.11).
- **Requirement on a package.** A package that needs cairn declares it, and the
  client resolves it under section 3.3.10. A client that cannot resolve it refuses the
  package, or runs the package on its fallbacks where the library is optional.

The name cairn is informative. A client needs the interface, and the requirement is on
the interface it claims, not on the name.

### 3.2.11 Feature sets and partial implementations

cairn is divided into named **feature sets**. Each has its own version:

| Feature | Covers | Sections |
|---|---|---|
| `layout` | Screens, nodes, bindings, variants | 6.2, 6.3 |
| `widgets` | The core widget vocabulary | 6.4 |
| `fallbacks` | Fallback chains and text rendering | 6.5 |
| `actions` | The `on` actions and keyboard operation | 6.6, 6.7 |
| `panels` | Panel lists | 6.8 |
| `frames` | Frames for panels and windows | 6.9 |
| `animation` | Transitions, states, effects and the `cairn.anim` calls | 6.17 |

Rules (normative):

1. **All or nothing per version.** An implementation declares a feature set at a
   version only when it implements every part of that version. There is no partial
   feature set. A client that draws some widgets of `widgets` declares no `widgets`
   at all, and reports the widgets it cannot draw (section 3.3.11).
2. **Declared, not assumed.** An implementation declares its feature sets in its
   library record (section 3.3.10). It MUST NOT declare a feature set it does not
   fully implement.
3. **Any subset is conforming.** A client MAY implement any subset of feature sets.
   A client that draws layouts but not panels declares `layout` and `widgets`, and
   nothing else.
4. **Verified.** The conformance suite (open question O7) tests each feature set. A
   client that declares a feature set and fails its tests is not conforming for
   that feature set, and MUST stop declaring it.

Example: a client that draws layouts and widgets, but has no panel or frame drawing,
declares `layout` and `widgets`. A package that needs panels declares them optional,
and the package's text panel list (section 3.2.8) is what that client shows.

### 3.2.12 Device switches and view targeting

A layout or a package changes for a client only through the rules below.

**Switches.** `<when>` and `<variant>` are evaluated against the client's
capabilities. A `<when>` test may combine:

- `class`: `graphical`, `cell` or `text` (section 3.2.1).
- `color`: the least colour tier the client must have, from `mono`, `ansi16`,
  `ansi256` or `truecolor` (section 3.2.14). The client's answer comes from telnet (section 2.2.2).
- `above` and `below`: the width in cells.
- `feature`: a cairn feature set the client declares (section 3.2.11).

A `<when>` element contains the content that applies while its test is true. A
`<variant>` element is an alternative for a class, used in place of the default
content of its parent node.

```xml
<gauge id="hull" value="{@Space.Damage.Stat:hull.cur}" max="{@Space.Damage.Stat:hull.max}">
  <when class="cell" below="80c" label="H"/>
  <variant class="cell" style="blocks"/>
</gauge>
```

**Audience.** A layout alternative inside a view (section 3.3.3) declares its `audience`:

- `all` (the default): usable by any client whose capabilities meet the view's
  `requires`.
- `client`: usable only by the client named in `for`.

**Capabilities first (normative).** A switch or view MUST be written against
capabilities. A switch or view that names a client (`client` on a `<when>`, or
`audience="client"` with `for`) is permitted only where capabilities cannot tell
two clients apart. Such a switch or view MUST be accompanied by a capability-based
one that covers every other client, so that a client that is not named still
receives a view. Packages that name a client everywhere are not conforming to this
rule.

**Resolution (normative).** For each view the client uses the first of these that
matches:

1. A `client` alternative whose `for` equals the name the client sent in `Core.Hello`,
   compared without regard to case.
2. An `all` alternative whose `requires` the client meets.
3. The text panel list (section 3.2.8), if the package has one.
4. Otherwise the view is not shown, and the client reports it (section 3.3.11).

Inside a layout, `<when>` and `<variant>` are evaluated the same way: the first that
matches is used, and content with no switch applies to every client.

**Predefined widget sets.** A `<layout>` alternative with `kind="widgets"` is a fixed
set of core widgets, with bindings, for a client that wants panels and not the full
layout. It is a complete alternative of its view, written in the same XML as any
layout (section 3.2.2), and it is matched like any other alternative (section 3.2.14).

A widget set carries **no geometry**. The client places its widgets with its own layout
system: a graphical client's panel layout, or a terminal client's flex grid. The package
gives only sizing and order hints on each widget (`weight`, `size` and `order`, section
6.2). A widget set is therefore not a GUI-only feature. A terminal client offers it in
its flex grid, and a client that draws only text offers it as a list. A package offers
it beside its full layouts:

```xml
<view name="console">
  <layout file="layouts/console-gui.layout.xml" requires="graphical layout widgets"/>
  <layout file="layouts/console-panels.xml" kind="widgets" requires="widgets"/>
  <layout file="layouts/console-floor.xml" requires=""/>
</view>
```

A player who wants widgets rather than an immersive layout sets `layout_mode` to `widgets`
(section 3.2.14). Widget sets are predefined in the package. The server does not
generate them.

### 3.2.13 The text comes first (client requirements)

GMCP+ games are text games. The graphics aid the text and never replace it. The rules
below are requirements on the **client**. A package can suggest a layout (rule 2),
but it cannot change the rules that protect the text. Every client that draws a
layout MUST meet them, whatever library it uses.

1. **The textport is always drawn.** Every screen contains one textport (section
   6.2). The client draws it on every screen, and in every class.

2. **Placement hints.** A `<textport>` may carry `side="left|right|stacked"` as a
   hint for placement. The player's setting (rule 3) overrides the hint.

3. **Player settings.** The client provides these settings, and the player's choice
   wins over any package:
   - `textport_default`: `compact`, `balanced` or `large`. The default is `balanced`:
     about 35% of the height in a stacked layout, or 50% of the width in a side layout,
     and at least 8 rows in a terminal. The values for `compact` and `large` are in
     the conformance set (open question O7).
   - `textport_layout`: `auto`, `left`, `right` or `stacked`. The default is `auto`:
     a side layout with the text on the left when the window is at least 120 cells
     wide, and a stacked layout below that.
   - `textport_max_cols`: in a side layout, the text is at most this many columns
     wide. The default is 80, and the allowed range is 60 to 120.

4. **Expand control.** The client provides a control that expands the textport to at
   least 80% of the height (stacked) or the width (side). When the textport expands,
   the other panels collapse into a one-line summary strip, built from their panel
   titles (section 3.2.8). They are restored when the control is toggled back. Toggling
   back returns the textport to the player's resting size.
   - The control is visible in the client's frame, labelled so that it contains the
     word `LOG`.
   - The control has a keyboard key, `F3` by default, which the player can rebind.
     In a terminal the control is also reachable in focus mode.

5. **Transitions.** The textport animates between states, and does not jump.
   - On a graphical client, the animation runs for 250 to 400 ms, with easing.
   - In a terminal, it runs in four whole-cell steps over 150 to 250 ms, or is
     instant when the terminal is slow.
   - Reduced motion makes every transition instant.
   - While a transition runs, the textport keeps accepting output, and the input line
     keeps accepting typing.

6. **Screen-off.** One key, `F4` by default and rebindable, hides the whole layout
   screen, so the text fills the window. Pressing it again restores the screen in its
   previous state. The client keeps applying data while the screen is off.

7. **Never covered.** No node, panel, variant, theme element or package may cover,
   clip, or take focus from the textport or the input line. A package may draw
   decoration outside the rectangle the client computes for the textport, and nothing
   more.

8. **Remembered.** The expanded or resting state and the screen-off state are kept
   for the session, across screen changes and layout changes.

9. **Packages cannot remove these controls.** A package MUST NOT hide, disable or
   replace the expand control, the screen-off control or the input line. A hint that
   conflicts with the player's settings is ignored.

Conformance to this section is tested by the geometry set in the conformance suite
(open question O7), at 80 by 24, 120 by 40, 1100 by 720 and 1600 by 900.


### 3.2.14 Serving layouts by capability

A layout targets a capability profile. The profile is built from four tiers:
**class**, **colour**, **width** and **feature sets**.

**Class (section 3.2.1).** `graphical`, `cell` or `text`.

**Colour tiers.** Telnet reports colour (section 2.2.2). The tiers are, from lowest:

| Tier | Meaning | Source |
|---|---|---|
| `mono` | No colour. Emphasis by weight, case and symbols only. | No colour bit in the telnet answer. |
| `ansi16` | The 16 ANSI colours. | The ANSI bit, without the 256 bit. |
| `ansi256` | The 256-colour palette. | The 256-colour bit, without the truecolor bit. |
| `truecolor` | 24-bit colour. | The truecolor bit. |

A graphical client reports the `truecolor` tier, because it draws its own colour.
A client that reports more than one tier is treated as having the highest.

**Width.** The number of cells across, from the telnet window size (NAWS). `width`
tests use `above` and `below` (section 3.2.12).

**Feature sets.** The cairn feature sets the client declares (section 3.2.11).

**Requirements.** A view's `requires` (section 3.3.3), and a `<when>` test (section
6.12), are lists of tokens. A token is a class (`graphical`, `cell`, `text`), a colour
tier (`mono`, `ansi16`, `ansi256`, `truecolor`), or a feature set name. A colour
token means **at least that tier**. A client meets a list when it meets every token.
For example, `requires="cell ansi256 widgets"` is a cell client with at least 256
colours that declares the `widgets` feature set.

**Choosing a view (normative).** For each screen or panel, the client considers the
views that match it, and uses the most specific one. A view is more specific when
it lists more tokens. Views with the same number of tokens are tried in document
order. A view with `audience="client"` (section 3.2.12) is tried first.

**Player setting `layout_mode`.** The client provides `layout_mode`, which answers the
player's question: do they want an immersive environment or a widget environment? It is
the default for a place the player has not chosen for before (section 2.3.5, rule 7).
The values are `immersive` (the default) and `widgets`. In `widgets` mode the client
offers the widget presentation first. The player can change it at any time, and the
choice is remembered per place.

**Views and alternatives.** A view is a named unit: a `<view name="...">` holds one or
more `<layout>` alternatives, each with its own `requires` (section 3.3.3). A request names
the view, and the client chooses among that view's alternatives. The server does not need
to know which alternative the client gets. The alternatives are matched by the most
specific rule above, and a `<layout>` with `audience="client"` is tried first.

**Floor (normative).** A view that offers a `cell` or `graphical` alternative MUST also
offer an alternative that needs no class and no colour token, `requires=""`. The client uses
that view when no richer view matches. A package with only a `text` view needs no
floor, because the text view already works everywhere.

**Profiles.** A layout built for one tier SHOULD be built to degrade into the tier
below it. The usual split is:

- one `graphical` view with full detail, for GUI clients;
- one `cell truecolor` view, for terminals with 24-bit colour;
- one `cell ansi256` view, for terminals with 256 colours;
- one `cell ansi16` view, for terminals with 16 colours;
- one `cell mono` view, for monochrome terminals, or a plain view as the floor.

A package does not need all five. It needs the views its layout actually changes.
The rest are covered by the floor and the fallbacks (section 3.2.5).

**Encoding.** Character encoding is not a tier. A client that cannot render UTF-8
receives the text in its encoding (section 2.2.2), and a package uses only the
characters the floor view names.

### 3.2.15 Widget catalogue and per-widget choice

A package MAY offer a **widget catalogue**: a list of individual widgets the player can
choose from, such as a contact list, a power display or a hull gauge. The catalogue is
declared in `package.xml` by `<widgets file="..."/>` (section 3.3.3).

```xml
<widgets format="1">
  <widget id="hull" name="Hull" group="power" default="true">
    <bar id="hull" value="{@Char.Vitals:hp}" max="{@Char.Vitals:maxhp}" label="Hull"/>
  </widget>
  <widget id="contacts" name="Contact list" group="sensors" default="true">
    <table id="contacts" rows="{@Space.Contacts:contacts}" selectable="true"/>
  </widget>
</widgets>
```

| Attribute | Meaning |
|---|---|
| `id` | The identifier. Unique in the package. |
| `name` | The label the player sees in the choice list. |
| `group` | Optional. A heading the choice list groups the widget under. |
| `default` | `true` or `false`: whether the widget is chosen before the player has chosen. |

A widget-set alternative (section 3.2.12) takes the catalogue with `<use ref="*"/>`, or
lists single widgets with `<use ref="id"/>`.

**Rules (normative).**

1. **The player chooses.** The client MUST provide a choice list for each package with a
   catalogue. It shows each widget's `name`, grouped by `group`, with the `default` as the
   starting state. The player can change the choice at any time.
2. **Only the chosen widgets are drawn.** A client MUST NOT draw a catalogue widget the
   player has not chosen. A package cannot force a widget on.
3. **Placement.** The client places the chosen widgets with its own layout system, as for
   any widget set (section 3.2.12).
4. **Missing data.** A chosen widget whose data is not available shows its label and
   nothing else. It is not an error.
5. **Stored per player.** The choices are kept per package and per player, across
   sessions.

### 3.2.16 Presentations of a view

A **presentation** is one way of showing a view to the player. A view offers presentations
from its alternatives (section 3.3.3), and the client offers the ones that match it:

| Presentation | Made from | Matches when |
|---|---|---|
| **Immersive** | A `<layout>` alternative with `kind="layout"` (the default kind). | Its `requires` are met. |
| **Widgets** | A `<layout kind="widgets">` alternative, with the player's catalogue choice (section 3.2.15). | Its `requires` are met. |

The client offers every presentation that matches (section 3.2.18), and the player
chooses one. Where one view has several immersive alternatives, the one with the most
specific match is the presentation offered for that class (section 3.2.14). The text
presentation is always available: it is the textport with the panel list (section 3.2.8).

---

### 3.2.17 Animation

Animation is presentation. It never changes game data, and it never holds back a data
message. A package declares animations in its layout and in its scripts. The tweening
and the effects come from cairn's `animation` feature set (section 3.2.11). A package
ships no tween code of its own.

**Kinds.**

- **Effects.** The standard effects of section 3.2.2 (`sweep`, `pulse`, `blink`, `scan`,
  `shimmer`, `flicker`), declared with `<animate>`.
- **Transitions.** A change of properties over time, declared with `<transition>`.
- **States.** Properties that hold while a state is on (`hover`, `down`, `focus`,
  `selected`), declared with `<state>`.

**Declarations.** All three are child elements of a layout's `<screen>`, or of its
`<art>`, and take a node id, an anchored group id or an svg-part id as `ref`:

```xml
<transition ref="marker"   on="show"          ms="350" ease="outBack"  to="y:410"/>
<transition ref="c_ship"   on="show"          ms="450" ease="outCubic" from="opacity:0,y:14"/>
<transition ref="textport" on="expand|shrink" ms="330" ease="outCubic"/>
<state      ref="logbtn"   on="hover"         fill="#fff993"/>
<state      ref="logbtn"   on="down"          scale="0.96" ms="60"/>
<animate    ref="alert_edge" effect="pulse"   when="{fn:onAlert}" period="1000"/>
```

| Attribute | Meaning |
|---|---|
| `ref` | The node, anchored group or svg-part to animate. |
| `id` | Names the transition, so another may name it in `after`. Optional. |
| `after` | The `id` of a transition that must finish first. Its `delay` then counts from that finish. A transition that was stopped counts as finished. A cycle of `after` references is refused at load. Optional. |
| `on` | The trigger. For a transition: `show`, `hide`, `change` (the node's bound value changed), `event:<type>` (a `GNext.Event` of that type, section 2.3.3), or `expand` or `shrink` for the textport. For a state: `hover`, `down`, `focus`, `selected`. Several triggers are separated by `\|`. An `<animate>` may also take `on` and `for` (its duration in ms) for a one-shot effect. |
| `to`, `from` | Property values, as `name:value` pairs separated by commas. `from` defaults to the current value. |
| `ms` | Duration in milliseconds, 0 to 5000. Default 200. |
| `ease` | An easing from the vocabulary below. Default `outCubic`. |
| `delay` | Milliseconds before the transition starts. Default 0. |
| `loop` | Repeat count, or `-1` for ever. Default 0. |
| `yoyo` | `true` to run back and forth on each loop. Default `false`. |

**Animatable properties (version 1).** `x`, `y`, `w`, `h`, `opacity`, `scale` (both axes),
`scaleX`, `scaleY`, `rotation`, `fill`, `stroke`, `glow`. A transition that names any other
property is refused at load and reported (section 3.3.11).

**Easings (version 1).** An easing is a name from this vocabulary. The curves are fixed by
the cairn version, and every cairn port gives the same values:

- `linear`, and `smooth` (`t²(3 - 2t)`).
- `in`, `out` and `inOut` each with each of: `Quad`, `Cubic`, `Quart`, `Quint`, `Sine`,
  `Expo`, `Circ`, `Back`, `Elastic`, `Bounce`. For example `outCubic`, `inOutSine`, `outBack`.
  `Back` overshoots, with `c₁ = 1.70158` and `c₃ = c₁ + 1`: `outBack` is
  `1 + c₃·(t - 1)³ + c₁·(t - 1)²`. `Elastic` and `Bounce` use the standard curves.
- `steps(n)`, with `n` a whole number from 1 to 100: `n` equal steps.
- `cubic(x1,y1,x2,y2)`: a cubic Bézier, with each value from 0 to 1 for the two
  control points' `x` values and any number for the `y` values.

The default is `outCubic`. A name outside this vocabulary, including any name from a
later cairn version, is refused at load and reported (section 3.3.11). It is never replaced
silently by another curve.

**How the animation runs.** A client's renderer steps every running animation. The scripts
start, stop and chain them through `cairn.anim`, but no script runs once per frame, and no
script touches the renderer's clock. Times are in milliseconds in every API and in the
layout. The renderer may convert them to its own clock internally.

**Code: the `cairn.anim` calls.** The same names in JavaScript and Lua (`cairn.anim` in
both). They are part of the `animation` feature set.

| Call | Does |
|---|---|
| `cairn.anim.tween(target, to, opts)` | Animates the properties in `to` from their current values. `opts` takes `ms`, `ease`, `delay`, `loop`, `yoyo` and `onDone`. Returns a handle. |
| `cairn.anim.effect(target, name, opts)` | Plays a standard effect. `opts` takes `period` and `ms`, the total time, optional. Returns a handle. |
| `cairn.anim.stop(handle, opts)` | Stops an animation. `opts.finish = true` jumps it to its end state. |
| `cairn.anim.pause(handle)`, `cairn.anim.resume(handle)` | Pauses or resumes an animation. |
| `cairn.anim.sequence(h1, h2, ...)`, `cairn.anim.parallel(h1, h2, ...)` | Runs handles one after another, or together. Returns a handle. |
| `cairn.anim.ease(name, t)` | Evaluates an easing curve for `t` from 0 to 1. |

A handle has `done` (true once it has finished or been stopped) and `onDone(fn)`. The
element methods are sugar for the calls above. A tween is `element.animate(to, opts)` in
JavaScript, and `el:animate(to, opts)` in Lua. An effect is `element.effect(name, opts)`,
and `el:effect(name, opts)`. The Studio's `gauge.animate("pulse", {ms: 300})` is the effect
form. The four-argument form `animate(prop, to, ms, ease)` that cairn-js has today remains
for one cairn version and is then removed.

A handle's `onDone` and the layout's `on-finish` report the same event.

**Triggers and hooks.** One mechanism serves both. The renderer raises two events, a
**change** when a bound value changes and a **finish** when a transition completes or
stops. Each is used in two ways:

- **A trigger** starts an animation with no code. `on="change"` on a transition runs it
  when the value changes. `on="show"` runs it when the node appears, and so on.
- **A hook** calls a function of the package. `on-change="fn"` on a bound node calls
  `fn(node, {from, to})`. `on-finish="fn"` on a transition calls `fn(transition)`. The
  function may start further animations through `cairn.anim`, which is the only way code
  starts or stops one.

The `onDone` of a `cairn.anim` handle is the same finish event as `on-finish`. A package
that uses a hook and a trigger on the same change gets both: the animation runs, then the
function is called. Functions are named by the layout and resolved by the package's entry
point (section 3.3.4). They run in the package's sandbox like any other code-behind.

**How cairn introduces them.**

- The `animation` feature set is part of cairn. A client that claims it provides the
  `cairn.anim` calls, the six effects, the properties and the whole easing vocabulary
  above. It claims the set only if it provides all of them (section 3.2.11, rule 1). A package
  that uses transitions, states or effects declares `animation` in its requirements. It
  names no library.
- A package cannot add an effect kind, an easing or an animatable property. Those come
  from a later cairn version, or from an optional library the package declares for each
  entry (section 3.3.10).
- A client that does not claim `animation` does not draw these declarations. A transition
  or state shows its end state at once, and an effect is not drawn. The client reports
  each one under section 3.3.11. The fallbacks of the node still apply (section 3.2.5).

**Rules (normative).**

1. **Reduced motion.** Under reduced motion (section 3.2.13), every transition and state
   completes at once. Effects keep their `period` times 4 and are not drawn with
   `flicker`, `blink` or `scan`.
2. **The text is the client's.** A package may not change the timing of the textport, the
   LOG control or the screen-off key (section 3.2.13). A transition on the textport (for
   `expand` or `shrink`) is advisory: the client's timing wins.
3. **Data wins.** A data message that arrives during a transition applies to the bound
   value at once. A running `change` transition continues from the current drawn value
   towards the new one.
4. **No hold-up.** An animation does not delay input, output or the next frame's data.
5. **Bounds.** A package may declare at most 64 transitions and states per layout. A
   `ms` above 5000 is refused.
6. **Chaining.** `after` (on a transition) and `cairn.anim.sequence` express the same
   order; a layout uses `after` and code uses `sequence`. `cairn.anim.parallel` starts
   handles together. A handle that is stopped or finishes releases the transitions that
   wait on it, in the same way.


### 3.2.18 Routes, regions and reads

A **route** maps a place (section 2.3.5) to a view. Routes are declared in the package
(section 3.3.3):

```xml
<routes>
  <route kind="ship"    view="shiproom"  region="chrome"/>
  <route kind="console" id="operations"  view="operations"/>
  <route kind="room"    id="transporter" view="transporter" priority="2"/>
  <route kind="room"                     view="corridor"/>
</routes>
```

**Rules (normative).**

1. **Match.** A route matches a place when the `kind` is equal and, if the route gives an
   `id`, the `id` is equal too. Nothing else is tested. There are no expressions
   (section 2.3.5).
2. **Regions.** A route names a `region`, which defaults to `main`. A region shows one
   view at a time. Different regions show at the same time, so a `chrome` region can show
   the ship's frame, alert pill and notice row alongside a `main` view.
3. **Specificity.** When several routes match one region, the most specific wins. A route
   with an `id` beats one without. Then the higher `priority` wins. Then document order.
4. **Removal is implicit.** When no place matches a route, its view is not shown. Nothing
   is sent to remove it.
5. **Views.** A route names a view of the package. The alternative is chosen by section
   6.14 and the presentation by section 3.2.16.
6. **No match.** With no route matching in any region, only the textport is shown.
7. **Reads.** A view declares, in `reads`, the data packages its bindings use, as a
   space-separated list. The client subscribes to them (section 2.3.1) when the view is
   shown, and releases them when it is hidden. A package the view does not declare is not
   subscribed for that view.
8. **Viewscreen.** A `viewscreen` widget (section 3.2.4) shows the contacts of the data
   package its view reads, while it is on screen. The events of a place, such as sightings
   and hails, reach the client whether or not a viewscreen is on screen (section 2.3.3).
9. **Ship chrome is a view.** The ship's frame, alert pill and notice row are an ordinary
   view in a `chrome` region, routed from `kind="ship"`. They need no separate mechanism.

### 3.2.19 Looks and theme packages

A **look** is how a view is drawn: colours, fonts, frame shapes and motion. The player
chooses it. The game may suggest one. The rules, in order:

1. **The player's choice.** The client's `look` setting. Its value is `auto` or the name
   of a look the client has. A named look always wins.
2. **The game's suggestion.** When the setting is `auto`, the `theme` of the place, or of
   the route that matched, is used if the client has that look.
3. **The default.** Otherwise, the look in the main package for that view.

A look other than the default is a **theme package**: a package with `kind="theme"` and no
code. Its look is a file in the theme-pack format of CMCP chapter 19, which is data only:
no code, no I/O, and no image data. A theme package is delivered and verified like any
other (sections 3.3.9 and 3.3.13), and it needs only the consent the player gives packages.
It is fetched when first chosen, not at login.

If a suggested or chosen look is not available, the default is used and the client reports
`missing_theme` under section 3.3.11. Nothing fails.

---

## 3.3 Packages

### 3.3.1 Archive

A GNext package is a **zstd-compressed tar archive**. Its standard extension is `.gnpk`.
The archive's first entry MUST be `package.xml`.

- Only regular files and directories are allowed. No symbolic links, hard links
  or device entries.
- By convention, script entries live under `scripts/js/` and `scripts/lua/`. The
  convention is for authors; the client uses the path in `package.xml`.
- File names match `[A-Za-z0-9._/-]{1,200}`. No `..`. No leading `/`. No duplicates.
- Any other file may sit beside them: layouts, images (PNG, WebP, GIF, SVG), CSS,
  sounds (OGG, WAV, MP3), fonts (WOFF2, TTF, OTF), and text. A package reads its
  own files by path. No package reads another package's files.

**Extensions.** The standard extension is `.gnpk`. A client MUST accept `.gnpk`.
`.wpk` is an alias for the same format, which WaypointMU uses. A client MAY accept
`.wpk`. The format does not change with the extension, and the extension carries no
meaning beyond the format.

### 3.3.2 Limits

A client MUST enforce these limits and MUST reject the whole package if any is
exceeded:

| Item | Limit |
|---|---|
| Archive size | 4 MiB, or lower if the server says so. |
| Unpacked total | 16 MiB. The ratio to the archive is at most 20. The zstd window is at most 8 MiB. |
| Files | 512. |
| One script module | 2 MiB. |
| Running packages per connection | 8. |

### 3.3.3 package.xml

```xml
<?xml version="1.0" encoding="UTF-8"?>
<package id="example-vitals" version="1.2.0" format="1">
  <title>Example vitals</title>
  <publisher name="Example Games" key="ed25519:4Qm..."/>
  <requires edition="1" api="1">
    <feature>GNext.Layout</feature>
    <feature>GNext.Subscribe</feature>
  </requires>
  <entries>
    <entry lang="js" file="scripts/js/main.js" priority="1">
      <library id="cairn" version="^1.0"/>
    </entry>
    <entry lang="lua" file="scripts/lua/main.lua" priority="2">
      <library id="cairn" version="^1.0" optional="true">
        <feature name="panels" version="1" optional="true"/>
      </library>
    </entry>
  </entries>
  <subscribe pkg="Char.Vitals"/>
  <views>
    <view name="console">
      <layout file="layouts/console-gui.layout.xml" requires="graphical layout widgets"/>
      <layout file="layouts/console-tui.layout.xml" requires="cell widgets"/>
      <layout file="layouts/console-panels-alt.xml" audience="client" for="ExampleClient"/>
      <layout file="layouts/console-floor.xml" requires=""/>
    </view>
  </views>
  <panels> ... </panels>
  <permission name="media" reason="Play the alert sound"/>
</package>
```

| Element | Meaning |
|---|---|
| `package` `id`, `version`, `format` | Identity. `id` matches `[a-z0-9][a-z0-9._-]{0,63}`. `version` is semver. `format` is `1`. |
| `scope` | `world` (a package a game delivers, which runs in its world) or `global` (a package the player installs, which runs in the client). Default `world`. A GMCP+ client accepts `world` packages (section 3.1.3). |
| `title` | Display name. |
| `publisher` | Optional. Name and signing key. |
| `requires` | The GNext edition and API version needed, and the features that MUST be present for the whole package. Libraries are declared by each entry point (section 3.3.4), not here. |
| `entries` | The script entry points, in order of preference, each with `lang`, `file`, `requires` and `priority` (section 3.3.4). |
| `subscribe` | Data packages the package needs while it runs. |
| `widgets` | Optional. The widget catalogue, in a file of its own (section 3.2.15). |
| `views` | The views the package offers. A `<view>` may give `reads`, the data packages its layouts read (section 3.2.18). Each `<view name>` holds `<layout>` alternatives. A `<layout>` has a `file` (or inline content), an `audience` (`all` or `client`), `requires` (tokens, section 3.2.14), and `for` when the audience is one client (section 3.2.12). A `kind` of `widgets` marks a predefined widget set. |
| `panels` | The panel list (section 3.2.8). |
| `routes` | Optional. The routes that map places to views (section 3.2.18). |
| `permission` | A capability the package asks for. See section 3.1.3. |

A client MUST reject a package whose `package.xml` is not well-formed, whose
`id` and `version` differ from the values the server announced, or whose
`requires` it cannot meet. Unknown elements and attributes MUST be ignored.

### 3.3.4 Entry points

A package lists one or more entry points, in order of preference. Each entry names a
language, a file and the capabilities it needs. An entry may also say which
clients it is for.

```xml
<entries>
  <entry lang="js"  file="main-truecolor.js" requires="cell truecolor widgets" priority="1"/>
  <entry lang="js"  file="main.js"           requires="widgets"                priority="2"/>
  <entry lang="lua" file="scripts/lua/main.lua"                                            priority="3"/>
</entries>
```

| Attribute | Meaning |
|---|---|
| `lang` | `lua` or `js`. |
| `file` | The entry file, a module in the package (section 3.3.1). |
| `requires` | Tokens, as in section 3.2.14: classes, colour tiers and feature sets. Optional; no tokens means any client. |
| `priority` | The order of preference. Lower runs first. Ties are broken by document order. |

An entry may declare the libraries it needs, as `<library>` children (section 3.3.10).
Those requirements belong to that entry only. A client that runs a different entry
does not need to meet them.

**Choosing an entry (normative).**

1. A client keeps the entries whose `lang` it can run and whose `requires` it meets.
2. From those, it keeps the entries whose `<library>` requirements it can resolve
   (section 3.3.10). An entry with no `<library>` children always passes this step.
3. From those, it takes the entry with the lowest `priority`.
4. It verifies that entry under section 3.3.7, and runs it.

**Exactly one entry runs.** A package runs one entry. The client does not run the
other entries. This replaces the earlier rule that a package with both languages
ran both entries.

**No entry matches.** The package still runs its layouts, which need no code, unless
the layouts themselves need a library, and then the package is refused. The client
reports that the code was not run (section 3.3.11, reason `not_implemented`).

**Shared modules.** Modules that more than one entry imports are part of the package
and are verified with it (section 3.3.7). An entry imports a module by its relative
path.

### 3.3.5 Terminal capability variants

A layout adapts to the client's classes inside the layout, with `<when>` and
`<variant>` (section 3.2.12). A package MAY also offer separate views per class: a
`layout` view for `graphical` clients and a `widgets` view for `text` clients, each
with its own `requires`. The client uses the view that matches it (section 3.2.12).

A package with one layout that every class may draw MUST mark that view
`audience="all"` and give fallbacks for every widget a class cannot draw
(section 3.2.5).

### 3.3.6 Signing and pinning

- A package is identified by `(id, version, sha256)`, where `sha256` is over the
  archive bytes.
- A package MAY be signed with ed25519 over the 32 raw SHA-256 bytes. The
  publisher key appears in `package.xml`.
- A client records the hash of each version it first loads, per origin. A later
  archive with the same version and a different hash MUST be refused.
- The first signing key seen for an `(origin, id)` pair is pinned (trust on first
  use). A new key with a new version applies, with a notice to the player. A
  rotation signed by the old key applies silently.
- An unsigned package is trusted by its hash pin only.

**Publisher keys.** A publisher's signing key is written in `package.xml`
(`publisher key="ed25519:..."`). The publisher makes that key available at a location of
its own choosing, such as its own site. The specification does not define a central
key registry. A registry, if one exists, is a separate document (open question O3).
A client pins the first key it sees for each game origin and package id, as above.

### 3.3.7 Verification

A client MUST verify, in order: the hash, the size, the signature if present, the
archive limits, `package.xml`, and every script before it runs. Any failure
rejects the whole package. A previously installed version keeps running.

### 3.3.8 Upgrade and rollback

A package upgrade is fetched and verified while the old version runs. At an idle
point the old version stops, and the new version starts with no in-memory state.
Packages keep what they need in their own storage.

The client keeps the previous version. If the new version fails to load, or
raises errors repeatedly in its first minute, the client reverts and reports the
failure.

### 3.3.9 Delivery

A server offers packages with `GNext.Package.Offer`:

```json
{"id": "example-vitals", "version": "1.2.0", "sha256": "…", "size": 84210,
 "url": "https://example.org/packs/example-vitals-1.2.0.gnpk"}
```

- `url` is optional. A server MAY instead send the archive inline, in chunks, for
  archives up to 128 KiB.
- **Base fetch.** When `GNext.Core.Welcome` carries `assets`, a package is fetched from
  `origin + base + "/blob/" + sha256`. The address is the hash of the exact bytes, so a
  file never changes at its address. A client MAY derive the address and ignore `url`.
  A `url` that is given MUST equal that address.
- A URL MUST be `https`. The client fetches it on the same origin as the game,
  unless the player has allowed another host.
- A client reports the outcome with `GNext.Package.State {id, version, state,
  reason?}`, where `state` is `running`, `refused` or `failed`.

### 3.3.10 Library requirements and resolution

An entry point declares the libraries it needs, as `<library>` children of its
`<entry>` (section 3.3.4). A package's requirements are the sum of its entries'
requirements. A client resolves only the entry it runs.

```xml
<entry lang="js" file="scripts/js/main.js" priority="1">
  <library id="cairn" version="^1.0"/>
</entry>
<entry lang="lua" file="scripts/lua/main.lua" priority="2">
  <library id="cairn" version="^1.0" optional="true">
    <feature name="panels" version="1" optional="true"/>
  </library>
</entry>
```

| Attribute | Meaning |
|---|---|
| `id` | The library's identifier, for example `cairn`. |
| `version` | A semver range. Caret notation is the usual form: `^1.0` means at least 1.0.0 and below 2.0.0. Before 1.0, a caret locks the minor version: `^0.2` means at least 0.2.0 and below 0.3.0. An open lower bound is written `&gt;=2.1`, since `>` is legal in an XML attribute, and `<` is written `&lt;`. |
| `optional` | `true`: the entry still runs without the library, using its fallbacks. |
| `feature` | Optional child elements naming feature sets the package needs from the library (section 3.2.11), with a `version` and an `optional` flag of their own. |

**A library package** is an ordinary `.gnpk` archive whose `package.xml` has
`kind="library"`. It declares what it provides and which host ABI it binds to:

```xml
<package id="cairn-lua" version="1.0.3" format="1" kind="library">
  <provides id="cairn" lang="lua" version="1.0.3">
    <feature name="layout" version="1"/>
    <feature name="widgets" version="1"/>
    <feature name="fallbacks" version="1"/>
    <feature name="actions" version="1"/>
  </provides>
  <abi name="host" version="2"/>
</package>
```

The **host ABI** is the client's internal interface that a library binds to. The
client owns it and versions it. GMCP+ requires only that a library name the host
ABI version it was built against.

**Resolution (normative).** For each required library the client MUST:

1. Look for an installed library that provides the `id` and `lang`, whose version is
   in range, and whose host ABI version is one the client implements. Use it.
2. If none is installed, look for a library package that meets the same test, in
   the client's library sources, and offer to install it. The player decides. A
   library package is verified, pinned and signed under section 3.3.6.
3. If the only matching library declares a host ABI the client does not implement,
   the client MUST NOT load it. It reports the library as `abi_mismatch`.
4. If no library meets a required (non-optional) requirement of an entry, the client
   MUST NOT run that entry. It tries the next entry (section 3.3.4). If no entry can run,
   the package is refused with `GNext.Package.State {state: "refused", reason:
   "missing_library"}`, unless its layouts need no code. An optional library that is
   missing is not an error.

The client chooses the library. A package MUST NOT name a library file, a URL or a
host ABI version. It names only the `id`, `lang`, `version` range and the feature sets
it needs.

**Features.** An implementation satisfies a requirement only if it declares every
feature the package names as required, at a compatible version (section 3.2.11). A
missing optional feature is not an error: the package runs and uses the fallbacks
for that feature. If the installed implementation lacks a required feature, the
client looks for another implementation that has it (step 2). If none does, the
package is refused with `missing_feature`.

### 3.3.11 Reporting what a client cannot do

A client that cannot draw or run something a package uses MUST say so. It sends:

```json
GNext.Support.Report {"package": "example-vitals",
  "items": [
    {"kind": "widget", "name": "radar", "reason": "unsupported_widget"},
    {"kind": "frame", "name": "floating", "reason": "unsupported_frame_type"},
    {"kind": "library", "name": "cairn", "lang": "lua", "reason": "missing_library"},
    {"kind": "event", "name": "impact.hit", "reason": "not_implemented"}
  ]}
```

| Field | Meaning |
|---|---|
| `package` | The package the items belong to. Optional: omit it for items that belong to the client as a whole. |
| `items` | List of `{kind, name, reason, lang?}`. `kind` is `widget`, `frame`, `event`, `library`, `package` or `feature`. |
| `reason` | `unsupported_widget`, `unsupported_frame_type`, `unsupported_content`, `missing_library`, `missing_feature`, `abi_mismatch`, `not_implemented`, `denied`. |

A client sends `GNext.Support.Report` after the install-time check, and again when
the set of unsupported items changes. A server MAY use the report to choose
other variants or fallbacks. A server MUST NOT treat a report as a reason to
disconnect the player.

The report is also how a client tells a package author what to provide. A
client SHOULD show the player what was reported, in the client's own words.

---

### 3.3.12 Script contract

Every script entry is written against this section. It uses only the standard language
and the core API below. cairn is optional and never needed to write an entry: it is for
drawing and advanced helpers, and it is declared per entry (section 3.3.10).

**Languages (normative).**

- **JavaScript.** ECMAScript 2020 as the sandbox provides it. Modules are the package's
  own files, imported by relative path. There is no `eval`, no `Function` constructor,
  no dynamic `import()`, no network, and no file access. Timers are `gnext.timer` only.
- **Lua.** Lua 5.1, the version the WaypointMU host runs (gopher-lua). The libraries are
  `base` (minus `load`, `loadstring`, `loadfile`, `dofile`), `string`, `table`, `math` and
  `coroutine`. There is no `os`, `io`, `debug` or `package`. `require` loads the package's own
  files by relative path. Code must not use Lua 5.2 or later features, such as `goto`, the
  `utf8` library or integer division. A host that upgrades its Lua version changes this rule
  by amending the specification, not silently.
- `start(gnext)`, called once after load, with the core API below. Optional.
- Any function a layout names (`on-change`, `on-finish`, `{fn:name}`, `when`). A layout
  naming a function the entry does not export is reported under section 3.3.11, reason
  `missing_function`, and the node shows its fallback.

Other exports are private to the package.

**Calling conventions (normative).**

| Named in | Called as | Returns |
|---|---|---|
| `{fn:name}` in an attribute | `fn(data)` | The value the attribute takes. |
| `when="{fn:name}"` | `fn(data)` | `true` or `false`. |
| `on-change="fn"` | `fn(node, {from, to})` | Nothing. |
| `on-finish="fn"` | `fn(transition)` | Nothing. |
| `gnext.on(...)` listener | see the core API | Nothing. |

`data` is the snapshot of every package the layout's screen reads, as one object keyed
by package name: `data["Space.Nav"].heading`. A package the layout did not subscribe to
is absent. Keys are the TitleCase package names exactly (section 2.1.4).

**The core API.** The object is `gnext`, in lowercase, as JavaScript and Lua name their global objects. Wire names keep their TitleCase (`GNext.Cmd`); only code uses `gnext`. The `gnext` object is the same in both languages. In JavaScript it is
`gnext.on(...)`. In Lua it is `gnext:on(...)`. The names are identical.

| Call | Does |
|---|---|
| `gnext.data(pkg)` | The current snapshot of a subscribed package, or `nil` if it has none yet. |
| `gnext.on("data", pkg, fn)` | Calls `fn(doc, patch)` after each update of `pkg`. `doc` is the full snapshot; `patch` is the change that was applied, or `nil` for a snapshot. Returns a handle. |
| `gnext.on("event", type, fn)` | Calls `fn(ev)` for each `gnext.Event` of that type. `type` may be `"*"` for all. `ev` has `type`, `level`, `text`, `data` and `t`. Returns a handle. |
| `gnext.off(handle)` | Removes a listener or timer. |
| `gnext.subscribe(pkg, opts)`, `gnext.unsubscribe(pkg)` | Asks for or stops a data package. Only packages listed in the package's `<subscribe>` elements (section 3.3.3) may be asked for; anything else is refused. `opts` takes `rate_ms`. |
| `gnext.send(verb, args, fn)` | Sends a `gnext.Cmd` (section 2.4). `fn(reply)` is called with the `gnext.Cmd.Reply`. Returns the command `id`. |
| `gnext.timer(ms, fn)` | Calls `fn()` once after `ms` milliseconds, at least 50. Returns a handle. |
| `gnext.log(level, text)` | Writes to the client's DevTools log, under the package's name. `level` is `info`, `warn` or `error`. |

Rules for the core API (normative):

1. **One thread.** A package's callbacks run one at a time, in order, on one thread.
   A callback MUST NOT block; `gnext.send` and `gnext.subscribe` return at once.
2. **Commands are the player's verbs.** `gnext.send` sends only what the player could
   type. It cannot send a message the protocol defines for the client alone.
3. **Subscriptions are declared.** A package that asks for a package it did not declare
   is refused (`not_subscribable`, section 2.3.1).
4. **Errors stay local.** An error in a callback is logged with `gnext.log`, and that
   callback is not called again for the same update. Three errors in ten seconds from
   one callback disable it and report it under section 3.3.11.
5. **Limits.** A callback has a time budget of 50 ms. A callback over budget is stopped,
   counted as an error (rule 4), and reported. Memory is within the package's limits
   (section 3.3.2). A timer below 50 ms is refused.

**Core and cairn.** Everything in this section is core. A package that declares cairn
(section 3.3.10) may use cairn's calls in addition, such as `cairn.anim` (section 3.2.17)
and the drawing helpers. A cairn call is never needed for `start`, for a hook, or for
the core API, and a client that cannot resolve cairn still runs the core API.

---

### 3.3.13 Caching

A client keeps every package it has verified, and it reuses them. It does not download a
package again because a session began, a connection was made, or a game was revisited.

**Rules (normative).**

1. **Key.** A cached archive is keyed by origin, `sha256` and package `id`. Two archives
   with the same `sha256` are the same bytes, so the key is exact. The address of a
   cached archive is its hash (section 3.3.9), so a cached file can never be stale.
2. **Reuse before fetch.** Before fetching, a client checks the cache for the offer's
   `sha256`. A hit is verified again (section 3.3.7) and used. A client MUST NOT fetch an
   archive it already holds under that hash.
3. **No conditional refetch.** An archive at a hash address is never revalidated. A
   client MAY revalidate an optional listing (`index.json`, or the welcome's `packages`)
   with a conditional request. It MUST NOT re-download an archive because the listing
   was revalidated.
4. **Verify on every use.** The hash and the signature are checked when a package is
   loaded from the cache, not only when it was first fetched. A cached archive that
   fails either check is deleted and reported under section 3.3.11, and the client fetches
   a fresh copy.
5. **Start without the network.** A client starts a package from its cache when the
   package is pinned (section 3.3.6) and the cache holds its `sha256`. It does not wait
   for the server to offer it again.
6. **Eviction.** A client MUST NOT evict a package that is running, or that is pinned by
   an installed package. Otherwise it evicts least recently used archives, within a size
   limit the player can set. Evicted packages are fetched again when offered.
7. **Per origin.** Archives from different origins are kept apart, so a package from one
   game cannot satisfy a request from another.
8. **Location.** The cache is in the client's own user data folder, never in a package
   folder, and never shared across players on the same machine.

---

### 3.3.14 Upload

A publisher may upload a package to the game through the game's own origin. The rules
follow the file-sharing model of CMCP (chapter 21): the server decides, and the client
only asks.

- The client sends `GNext.Package.Upload {id, version, size, sha256}`.
- The server answers with `GNext.Package.Upload.Slot {id, method, url, expires, max_size}`,
  or with `GNext.Package.Upload.Deny {id, err, hint}`.
- With a slot, the client sends the exact bytes of the archive in one HTTP `PUT` to `url`.
  A small archive, up to 128 KiB, MAY instead be sent inline in
  `GNext.Package.Upload.Chunk {id, n, of, data}` messages.
- The server checks the hash, the signature and the publisher's permission. It then reports
  the result with `GNext.Package.State`.
- **The server is authoritative.** It may refuse at any step, whatever the client believed,
  with `denied`, `too_large` or `not_permitted`.
- **Consent.** The client never uploads without showing the player what will be sent, and
  the player's consent to that upload.

### 3.3.15 Validation

A package is valid when it passes both of these:

1. **Structure.** Its XML files match the published schemas (open question O4). The schemas
   check element names, attribute names, types and required attributes, for `package.xml`,
   layouts, routes, sound maps and widget catalogues.
2. **Rules.** The checks that a schema cannot express, run by `wpmupkg check`:
   - every `ref` in a layout names a node or a group of its `<art>` file;
   - every `{fn:name}`, `on-change`, `on-finish` and `when` names a function the entry exports;
   - every easing and animatable property is in the version-1 vocabulary (section 3.2.17);
   - no `after` cycle, and no transition over the limits (section 3.2.17, rule 5);
   - every `reads` package and every `<subscribe>` package exists;
   - every route names a view the package offers;
   - every sound file exists, and fits the limits of section 2.6.3;
   - a theme package has no code (section 3.2.19);
   - every entry's library requirements can be written as caret ranges (section 3.3.10).

A client refuses a package that fails either check, under section 3.3.11.

---

### 3.3.16 Sound map

**Sound map file.** A package that supplies sounds names them in `sounds/map.xml`:

```xml
<sounds format="1">
  <event name="alert.red"     file="sounds/red-alert.ogg" priority="8" volume="0.8"/>
  <event name="weapon.phaser" file="sounds/phaser.wav"    priority="5"/>
  <event name="ui.select"     file="sounds/click.ogg"     on_stop="ui.release"/>
</sounds>
```

- `name` is an event of the core vocabulary above, or an event in the package's own
  namespace (section 2.3.3).
- `file` is a path inside the package. The file is Ogg or WAV, and the limits above apply.
- `priority` and `volume` are optional. Without them the event's default applies.
- `on_stop` names the event whose sound plays when this one fades out.
- A file that is missing or fails to decode is reported under section 3.3.11. The event then
  falls back to the sound set's recipe, then to the terminal bell, then to silence.
- The player's own local sound folder is never referenced here (section 2.6.3).

---
