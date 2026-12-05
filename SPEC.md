# GMCP+ 1.0

Status: **draft for review.** Sections marked *Open* need a decision. Nothing
here is final until the owner review is complete.

Licence: MIT. This specification names no product as normative. Implementations
are named only in informative notes.

Keywords MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in RFC 2119.

---

## 1. Scope and goals

GMCP+ is a superset of GMCP. It keeps the GMCP wire exactly as GMCP defines it,
and adds, on top of it:

1. **Negotiated feature packages** under the `GNext.` namespace: handshake,
   commands, subscriptions with live data, events, places, routes and layouts.
2. **A declarative presentation layout** (`GNext.Layout`): what a game wants
   shown, described as data, that any client may draw or degrade.
3. **A package format**: a signed, sandboxed archive with a `package.xml`
   manifest, one or more entry points in Lua or JavaScript, and variants for
   different terminal capabilities.

GMCP+ does not replace GMCP, does not redefine any GMCP package, and does not
require any particular client library or scripting API.

### 1.1 Non-goals

- GMCP+ does not define how a client draws a layout. A library does that. A
  conforming client may draw a layout with any library or none. What GMCP+ does
  define is how a package declares the library it needs, how a client checks it at
  install time, and how a client reports what it cannot draw (sections 6.10 and 7.10).
- GMCP+ does not define a scripting API. Packages get whatever API their
  client offers, within the limits of section 7.
- GMCP+ does not add a new Telnet option. It runs on option 201.
- GMCP+ does not define a client's host ABI. That interface belongs to each client. A
  library binds to it, and the resolution rules in section 7.10 use only its version.
- GMCP+ does not define the content of game packages such as `Char.Vitals`;
  those are defined by their own specifications (section 2.4).

### 1.2 Design principles

1. **Additive.** A GMCP-only client sees nothing new. A GNext client only uses
   what both sides advertise.
2. **Data, not code, on the wire.** Packages run only from signed archives the
   client has verified. Nothing executable arrives as a message.
3. **Degrade, don't fail.** Every feature has a text or panel-list fallback.
4. **Neutral.** No product name appears in normative text.

---

## 2. The wire layer (GMCP, as GMCP+ reads it)

### 2.1 Negotiation

GMCP runs as Telnet option 201 (`0xC9`), negotiated like any other option.

```
Server -> IAC WILL 201       ff fb c9    "I can send GMCP."
Client -> IAC DO   201       ff fd c9    "Send it."
```

- GMCP is on when the server has seen `IAC DO 201` after its `IAC WILL 201`,
  and has not since seen `IAC DONT 201` or `IAC WONT 201`.
- A client that implements GMCP MUST answer `IAC DO 201` to `IAC WILL 201`.
- A client SHOULD send `Core.Hello` and `Core.Supports.Set` as its first
  messages after the option is on (section 2.3).

Reference: the GMCP standard as documented on [mudstandards.org](https://mudstandards.org/category/gmcp)
and the [Gammon Forum copy](https://www.gammon.com.au/gmcp). GMCP+ takes its
framing and `Core` rules from there and does not restate them in full.

### 2.2 Framing

```
IAC SB 201 <body> IAC SE
body = package-name [ SP json-text ]
```

1. **Package names** are ASCII and match `^[A-Z][a-z0-9]*(\.[A-Z][a-z0-9]*)*$`,
   at most 64 bytes. Each segment is one capital letter followed by lowercase
   letters or digits. Underscores and capitals inside a segment are not allowed.
   The rule is taken from the CMCP 0.2 precursor (section 13), and it keeps
   names identical to the names a server generates from its own internal
   identifiers.
2. After the name there is either nothing, or one space (`0x20`) and one JSON
   value (RFC 8259) encoded as UTF-8. A body that ends in trailing spaces has
   no payload.
3. **IAC doubling.** Every `0xFF` byte inside the body MUST be sent as `ff ff`.
   A receiver MUST collapse `ff ff` to `ff` before parsing. A `0xFF` left after
   collapsing is invalid UTF-8 and MUST cause the message to be dropped.
4. **Terminator.** The body ends at the first `IAC SE` (`ff f0`). A lone `0xF0`
   byte is data, because it begins four-byte UTF-8 sequences. A receiver MUST
   NOT end a body on a lone `0xF0`.
5. **Compact JSON.** Senders SHOULD produce compact JSON. Receivers MUST accept
   any valid JSON.
6. **Size.** Each side announces the largest body it accepts (section 4.2). The
   default when none is announced is 16 384 bytes. A receiver that gets a larger
   body MUST discard it, continue reading to `IAC SE`, and keep the connection.

### 2.3 The Core package

GMCP+ uses `Core` exactly as the GMCP standard defines it:

| Message | Direction | Meaning |
|---|---|---|
| `Core.Hello {client, version}` | client to server | Identifies the client. MUST be the client's first GMCP message. Both fields are required. |
| `Core.Supports.Set [ "Name version", ... ]` | client to server | Replaces the client's list of supported packages. |
| `Core.Supports.Add` / `Core.Supports.Remove` | client to server | Adds or removes entries. |
| `Core.Ping` / `Core.Ping <rtt>` | both | Round-trip timing. |
| `Core.KeepAlive` | client to server | Resets the server's idle timer. |
| `Core.Goodbye "text"` | server to client | Sent before the server disconnects. |

The keys in `Core.Hello` are JSON keys and are case-sensitive. See section 2.4.

### 2.4 Names and case

- **Package and message names use TitleCase:** each dot-separated segment starts
  with an uppercase letter and continues with lowercase letters or digits (for
  example `Core.Hello`, `Char.Vitals`, `GNext.Subscribe`). This is the form
  mudstandards uses for its packages (see [Core](https://mudstandards.org/gmcp/core)
  and [Char](https://mudstandards.org/gmcp/char)). Section 2.2 gives the exact
  pattern.
- **Senders MUST send `GNext.*` names in TitleCase.** Receivers match all package
  names case-insensitively, so a client that receives a lowercase or mixed-case
  name from another package does not fail.
- Some mudstandards proposals use lowercase segments (for example `mudstd.room`).
  This specification does not adopt them as GMCP+ names. They are recognised only
  if they are adopted under their own specification (section 2.5).
- **Name matching** is case-insensitive. The Achaea GMCP specification says so for
  module and message names. The GMCP+ reading is the same.
- **JSON keys are case-sensitive. *Open (O1):*** mudstandards mixes forms: the
  Core page example uses `"Client"` and `"Version"`, and its schema uses
  `"client"` and `"version"`. This specification proposes lowercase keys, because
  the schema is the formal definition. The owner must confirm this.

### 2.5 Other packages

Game packages such as `Char.Vitals` or `Room.Info` are defined by their own
specifications. GMCP+ does not redefine them. A GMCP+ client treats them as
ordinary GMCP packages. A server MAY send them to any GMCP client.

GMCP+ recognises the following packages in common use. Recognising a package
means a client does not treat it as unknown, and a client MAY use it. It does
not mean the package is part of GMCP+.

| Package | Specified by | Used for | Status in GMCP+ |
|---|---|---|---|
| `Core.*` | mudstandards (Core) | Handshake, keep-alive, ping | Required (section 2.3) |
| `Char.Base`, `Char.Name`, `Char.StatusVars` | mudstandards (Char) | Identity and static character data | Recognised |
| `Char.Vitals` | mudstandards (Char) | Health and other live values | Recognised; a `bar` or `gauge` binding source |
| `Char.Skills`, `Char.Items` | IRE and mudstandards | Skills and inventory | Recognised |
| `Room.Info`, `Room.Players`, `Room.AddPlayer`, `Room.RemovePlayer`, `Room.WrongDir` | mudstandards (Room) | Current room and its occupants | Recognised |
| `Comm.Channel` | Aardwolf, via mudstandards | Chat channels | Recognised |
| `Group` | Aardwolf, via mudstandards | Group members | Recognised |
| `Config` | Aardwolf, via mudstandards | Reading and changing game options | Recognised |
| `Client.Media` | Mudlet, via mudstandards | Sound, music and video | Kept as Mudlet's file-playback model (section 9.2) |
| `Client.GUI` | Mudlet, via mudstandards | Automatic UI package offer after login | Open (section 9.2) |
| `Client.Typing` | SharpMUSH, via mudstandards | Typing indicators for the room and other scopes | **Embedded** (section 14.2) |
| `Char.Login` | Mudlet, via mudstandards (draft) | Sending credentials and login methods | **Embedded** with security rules (section 14.1) |
| `Mudstd.Frame.*` | mudstandards (proposal) | Frames: windows, docks, tabs, terminal and image content | **Adopted** as `GNext.Frame.*` (section 6.9) |
| `Mudstd.Resources.*` | mudstandards (proposal) | Gauges for stats (health, mana) | Candidate, overlaps with layout bindings (O8) |
| `Mudstd.Dialog.*` | mudstandards (proposal) | Talking to NPCs; dialogue choices | Candidate (O8) |
| `Loci.Menu`, `Loci.Hotkey` | LociTerm, via mudstandards | Server-defined menus and hotkeys | Candidate, overlaps with command catalogue (O8) |
| `MSDP` over GMCP | Mudhalla, via mudstandards | MSDP variables inside GMCP | Recognised, not defined |

Mudstandards marks many of these as proposals. A proposal is recognised but not
adopted until its own specification is final.

---

## 3. Negotiating GNext

### 3.1 Announcing support

A GNext client announces GNext features with `Core.Supports`, as it would any
package. The entries are `Name version` strings:

```
Core.Supports.Set [ "GNext.Core 1", "GNext.Cmd 1", "GNext.Subscribe 1",
                    "GNext.Layout 1", "GNext.Package 1" ]
```

Integrity (`GNext.Integrity 1`, section 4.2.1) is optional and negotiated the same
way. A feature is active only when both sides advertise it. A server that does not
see `GNext.Core` in the list MUST NOT send any `GNext.*` message except those
the client has asked for.

### 3.2 The handshake

```
client -> Core.Hello {...}
client -> Core.Supports.Set [ "GNext.Core 1", ... ]
server -> GNext.Core.Welcome {...}
client -> GNext.Core.Client {...}
```

**`GNext.Core.Welcome`** (server to client) carries:

| Field | Meaning |
|---|---|
| `edition` | The GNext edition. This specification is edition `1`. |
| `server` | Optional object: name and version of the server. Informative. |
| `features` | Object: feature name to the version the server will use, for the features both sides list. |
| `limits` | `max_body` (bytes), `max_subs` (active subscriptions), `max_cmd_per_s` (commands per second). |
| `commands` | Optional. The command catalogue (section 5.2). |
| `packages` | Optional. Packages the client may offer to install (section 7.9). |
| `assets` | Optional. `{origin, base}`: where the server's packages are fetched (section 7.9). |

**`GNext.Core.Client`** (client to server) carries the client's presentation
capabilities:

| Field | Meaning |
|---|---|
| `classes` | Array of presentation classes the client can draw: `graphical`, `cell`, `text` (section 6.1). |
| `widgets` | Optional. Names of the optional widgets the client implements (section 6.4). Core widgets are never listed. |
| `max_body` | Optional. The largest body the client accepts, if it differs from the default. |

Colour depth and character encoding are not sent here. They come from telnet:
the server reads them from the TTYPE cycle (MTTS bit field, ANSI, UTF-8, 256
colours, truecolor) and from the CHARSET option. Telnet reports what the client
claims to render. `GNext.Core.Client` reports what it can draw, which telnet cannot.

A server MUST choose layout variants (section 6.3) using `GNext.Core.Client` and
the telnet colour and encoding answers. A client that sends no `GNext.Core.Client`
is treated as `classes: ["text"]`.

### 3.3 Changing features

A client changes its features with `Core.Supports.Add` or `Core.Supports.Remove`.
The server MUST send a new `GNext.Core.Welcome` after any change to a `GNext.*`
entry. The new Welcome replaces the previous one. Subscriptions and places that
depend on a removed feature MUST be ended by the server, and the server SHOULD say
so in a `GNext.Event` (section 4.4).

---

## 4. Live data and subscriptions (`GNext.Subscribe`)

### 4.1 Subscriptions

| Message | Direction | Meaning |
|---|---|---|
| `GNext.Subscribe {subs: [{pkg, rate_ms?, args?}]}` | client to server | Asks for data packages. |
| `GNext.Unsubscribe {pkgs: [...]}` | client to server | Stops data packages. |
| `GNext.Subscribed {subs: [...]}` | server to client | The complete active set after each request, each entry with `source` (`client` or `server`) and, for rejected requests, `ok: false` and `err`. |

Error codes for rejected requests: `not_subscribable`, `too_many_subs`,
`no_such_package`.

**Where subscriptions live.** A subscription belongs to a **session**, not to a player.
A session is the server's record of one connection and everything the client asked for
on it. The rules (normative):

1. Two connections of one player have two sessions, and two separate subscription sets.
2. A session can outlive a dropped link if the server keeps it. A client that reconnects
   may resume it, and then its subscriptions carry on.
3. A session ends when the server restarts, or when the server drops it. The subscriptions
   of an ended session are gone.
4. A new session starts with an empty set. `GNext.Core.Welcome` then sends the snapshot the
   client needs, including its current place (section 4.5) and the packages it should
   subscribe to.

The client never assumes that a subscription survived: after any connect it reads the
`GNext.Subscribed` reply, not its own memory.

`rate_ms` is the minimum interval between updates, from 100 to 60 000. A server
MAY apply a higher floor and MUST report the interval it granted in
`GNext.Subscribed`. `args` are package-defined. Unknown args are ignored.

A server MUST answer a subscription with a full snapshot (section 4.2), then send
updates. A server MUST NOT send data for a package the client has not subscribed
to.

### 4.2 Data messages

Every data message of a subscribed package carries exactly one payload key, which
says what kind of message it is, and an optional time:

| Key | Meaning |
|---|---|
| `f` | A **snapshot**: the whole document. Replaces the client's document. |
| `p` | A **patch**: a JSON Merge Patch (RFC 7386). Applied to the client's document. |
| `t` | Optional server time, in milliseconds since the Unix epoch. |

Exactly one of `f` and `p` is present. A message with both, or neither, MUST be
dropped.

```json
{"f":{"hp":40,"maxhp":60}}
{"p":{"hp":38}}
```

Merge-patch rules (RFC 7386): objects merge recursively, a `null` value deletes the
key, and arrays and scalars replace. Package documents SHOULD use keyed maps, not
arrays, where entries have identity, so that a patch can address one entry.

**Plain client rules.** A client that has not negotiated integrity (section 4.2.1)
relies on TCP for order and delivery.

| Message | Condition | Action |
|---|---|---|
| `f` | any | Replace the document. |
| `p` | a document is held | Apply the patch. |
| `p` | no document is held | Drop it, and request a snapshot (section 4.2.1, resync). |

**Resync.** `GNext.Resync {"pkg": "Char.Vitals"}` (client to server) asks for a
snapshot. A client SHOULD send at most one resync per package per second. A server
MUST answer a resync for a subscribed package with a snapshot.

### 4.2.1 Integrity (optional feature GNext.Integrity)

Integrity adds a counter to every data message, so a receiver can detect a gap,
a duplicate or stale data, and so that a relay that drops or reorders messages can be
detected. It is an optional feature, and it is negotiated.

**Negotiation.** A client that implements integrity announces `GNext.Integrity 1`
with `Core.Supports`. The server MUST send the counter only on connections where the
client has announced it. A client that has announced it MUST accept the counter.
A client that has not announced it receives the plain form of section 4.2.

**The counter.** With integrity on, every data message also carries `q`:

```json
{"q":4294967297,"f":{"hp":40,"maxhp":60}}
{"q":4294967298,"p":{"hp":38}}
```

`q` packs two numbers:

```
q = epoch × 2^32 + seq
```

- `epoch` is the epoch the message belongs to. It starts at 0 for a connection and
  increases when the underlying world changes (for example, a character is replaced).
  The epoch MUST be less than 2^21, so that `q` stays below 2^53 and a JavaScript
  client reads it exactly.
- `seq` is the sequence number within the epoch, from 1 to 2^32 - 1. Each epoch
  starts at `seq` 1 for each package.

Because the epoch is in the high bits, `q` increases strictly across epochs. The
first message of a new epoch is always a snapshot, so no separate epoch message is
needed.

**Packing (server).** For each subscribed package the server keeps the current
epoch `E` and the last sequence number `S`:

1. To send a snapshot: `S = S + 1`, then send `{"q": E×2^32 + S, "f": document}`.
2. To send a patch: `S = S + 1`, then send `{"q": E×2^32 + S, "p": patch}`.
3. To start a new epoch: `E = E + 1` and `S = 0`, then send a snapshot. The server
   MUST NOT send a patch in a new epoch before that snapshot.

**Unpacking (client).** For each message:

1. Read `q`. It MUST be an integer from 0 to 2^53 - 1, or the message is dropped.
2. Compute `epoch = floor(q / 2^32)` and `seq = q mod 2^32`.
3. Apply the rules below, with `last` the largest `q` the client has applied for the
   package.

**Client rules.**

| Message | Condition | Action |
|---|---|---|
| `f` | `q > last` | Replace the document. Set `last = q`. Clear any desync. |
| `f` | `q <= last` | Drop it. It is old. |
| `p` | no document yet, or desync set | Drop it, and request a resync. |
| `p` | `q == last + 1` | Apply the patch. Set `last = q`. |
| `p` | `q <= last` | Drop it. It is a duplicate or old. |
| `p` | `q > last + 1` | A gap. Set desync, and request a resync. |

A new epoch is a snapshot with a higher `q`, so the first rule handles it. A patch
that arrives ahead of its epoch's snapshot is a gap, and the last `p` row above
requests a resync.

**Resync with integrity.** `GNext.Resync {"pkg": "Char.Vitals", "have": q}` asks for a
snapshot. The server answers with a snapshot whose `q` is the next counter value for
that package.

**Relays.** A relay that may drop or reorder messages SHOULD announce integrity.

### 4.3 Events

`GNext.Event {type, level?, text?, data?, t?}` (server to client) reports one-off
happenings. Events carry no `seq`. Event types are defined by the package that
emits them. Clients SHOULD show unknown event types as text.

### 4.4 Event examples and notices

A server uses `GNext.Event` with `type: "notice"` to tell the player something the
client should show as a line of text. Clients MUST show notices even if they do
not draw a layout.

### 4.5 Places (`Player.Place`)

The client needs to know where the player is, so it can choose the views to show. That
is state, not a happening, so it is a data package, `Player.Place`, and not a message
stream. It is subscribed like any package (section 4.1), its snapshot comes on subscribe,
and each change is a patch (section 4.2).

```json
{"places": [
  {"kind": "ship",    "id": "ss-booty-king", "label": "SS Booty King", "theme": "federation"},
  {"kind": "console", "id": "operations",    "label": "Operations",    "ship": "ss-booty-king"},
  {"kind": "room",    "id": "transporter",   "label": "Transporter Room", "ship": "ss-booty-king"}
]}
```

Each entry of `places` has:

| Field | Meaning |
|---|---|
| `kind` | The game's name for the kind of place. The specification defines no kinds. A game uses its own names, and routes (section 6.18) match on them. |
| `id` | The identifier of the place, unique within its kind. |
| `label` | Optional. The name the player sees. |
| `ship` | Optional. The `id` of the ship the place is on. |
| `theme` | Optional. A suggested look (section 6.19). The client may ignore it. |

**Rules (normative).**

1. **Order.** `places` is replaced as a whole on each change, because an array is replaced
   whole in a merge patch (section 4.2). The sequence number of section 4.2 orders the
   changes, so no separate counter is needed.
2. **Only the game changes it.** The server sets places when the player moves, mans a
   console, boards or leaves a ship, or is moved by an admin or a script. The client
   never sends a place.
3. **Empty is valid.** An empty `places` list means the player is in no place with a
   screen. The client shows only the textport.
4. **Text is never replaced.** A place changes the screens, never the textport
   (section 6.13).
5. **Closing is local.** Hiding a screen (screen-off, section 6.13) sends nothing. The
   game decides when a place ends, by changing `places`.
6. **Requirements.** A client subscribes to `Player.Place` only if it advertised
   `GNext.Layout` (section 3.1).
7. **Remembered choice.** The client remembers the player's presentation choice for each
   place, keyed by game origin, `kind` and `id`, and offers it again when the place
   returns. A new place uses the `layout_mode` default (section 6.14).


---

## 5. Commands (`GNext.Cmd`)

### 5.1 Messages

```json
-> GNext.Cmd {"id": 17, "cmd": "item.get", "args": {"item": "42"}, "epoch": 1}
<- GNext.Cmd.Reply {"id": 17, "ok": true}
<- GNext.Cmd.Reply {"id": 21, "ok": false, "err": "not_available",
                    "hint": "You cannot do that from here."}
```

| Field | Meaning |
|---|---|
| `id` | Integer from 1 to 4 294 967 295, chosen by the client. Unique among outstanding and recent commands. |
| `cmd` | A verb name matching `^[a-z][a-z0-9]*(\.[a-z][a-z0-9_]*)+$`. |
| `args` | Object. Keys and types are as the verb's catalogue entry defines. |
| `epoch` | Optional. The epoch the client believes is current. The server answers `stale_epoch` on a mismatch. |
| `text` | Optional. `auto` (default) or `none`. `none` asks the server not to echo the typed form. |

Reply fields: `id`, `ok`. On failure: `err` (code), optional `hint` (text for
the player), optional `hint_cmd` (a typed command that fixes the problem). On
success: optional `result` object.

### 5.2 The catalogue

`GNext.Core.Welcome.commands` lists the verbs the client may send. Each entry has:

| Field | Meaning |
|---|---|
| `name` | The verb. |
| `args` | Map of argument name to `{type, min?, max?, maxlen?, values?, pattern?, required?}`. Types: `int`, `number`, `string`, `text`, `id`, `bool`, `enum`. |
| `mutating` | `true` if the verb changes game state. A client MUST show the player what it sends for a mutating verb. |
| `text` | The equivalent typed command, with `{arg}` placeholders. |
| `rate_per_s` | Maximum sustained rate for this verb. |

The server re-validates every command. Client-side validation only avoids pointless
sends.

### 5.3 Error codes

| Code | Meaning |
|---|---|
| `unknown_cmd` | No such verb. |
| `bad_args` | Arguments do not match the catalogue. |
| `not_available` | The verb is not available in the current context. |
| `stale_epoch` | The epoch does not match. |
| `rate_limited` | Too many commands. |
| `denied` | Refused by the game. |

---

## 6. Presentation (`GNext.Layout`)

### 6.1 Presentation classes

A client draws a layout in one of three classes. A client advertises the classes
it can draw in `GNext.Core.Client.classes`.

| Class | Surface |
|---|---|
| `graphical` | Pixels. Vector and raster images allowed. |
| `cell` | A character grid. Colour depth from `color`. |
| `text` | Lines of text. Panels are drawn as lists. |

A client MUST draw at least one class it advertises. A layout that offers no
variant for the client's classes is handled by section 6.5.

### 6.2 The layout document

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
| `<widget ...>` | A node. The element name is a widget from the vocabulary (section 6.4). |
| An attribute without braces | A literal property value. |
| An attribute in braces, `{@Package.Name:field}` | A bound property. A data path, re-evaluated when its value changes. A bound property overrides a literal of the same name. |
| `<vbox>`, `<hbox>`, `<grid>`, `<stack>` | Containers. They lay out their children in that direction. |
| `weight`, `size`, `gap`, `pad`, `order` | Layout hints (see Units below). `order` is the position among siblings. |
| `fallback="a b"` | Ordered widget names to try if the client does not draw the widget (section 6.5). |
| `show-if="{@path}"` | Shown while the bound value is `true`. |
| `accessible-name` | The accessible name of the node. |
| `id` | The identifier of the node. Required when the node is bound, addressed by an action, or used as a frame id (section 6.9). |
| `<on event="click" cmd="verb" args='{...}'/>` | An action child (section 6.6). |
| `<art src="art/x.svg">` | An SVG file of the package. Its named groups are anchors (below). |
| `anchor="group-id"` | Places the node over the named group of the layout's `<art>`. The node takes that group's bounds. |
| `<svg-part ref="group-id" fill="{fn:name}"/>` | Recolours a named group of the `<art>` from script. |
| `<animate ref="id" effect="name" when="{fn:name}" period="ms"/>` | Plays a standard effect on a node or an anchored group while the function returns `true`. Section 6.17. |
| `<when>` and `<variant>` | Device switches (section 6.12). |

A layout may place its nodes on an SVG drawing. The drawing is a file of the package
(section 7.1). Each named group in it is an **anchor**. `<art>` names the file, and a node
with `anchor="group-id"` takes that group's bounds. A `<svg-part>` recolours a group from
script, through a function, with the same rules as a bound value. A client that cannot
draw SVG uses the fallback of the node (section 6.5), or places the node by its own grid.

**Animation.** `<animate>` plays one of the standard effects while its condition holds.
The standard effects are the kinds a theme may name: `sweep`, `pulse`, `blink`, `scan`,
`shimmer` and `flicker`. A client implements each kind itself, and an effect the client
does not implement is not drawn. The condition is a function, as for a bound value. The
`period` is in milliseconds. Under reduced motion an effect is drawn at four times its
period, and `flicker`, `blink` and `scan` are drawn static (section 6.17, rule 1). A package cannot add an effect kind. A custom effect is made from script,
through the `cairn.anim` calls (section 6.17). Transitions and states are declared in the
same layout (section 6.17).

A layout reads game state in two ways only:

- **A data path**, written `{@Package.Name:field}`. The client reads the value and
  re-evaluates it when it changes. The path is the only form a layout uses for a plain
  value.
- **A function**, written `{fn:name}`. The name refers to a function the package's
  script defines (section 7.4). The client calls it with the current data, and uses the
  value it returns. A function is how a layout expresses a condition or a calculation,
  such as a colour that changes when a value is low. An attribute may name only one
  function. A function that is missing leaves the attribute unset, and the client
  reports it (section 7.11).

A layout contains no expression language (open question O6, closed).

A screen's children may be nodes directly. The outermost container is optional, and in a widget set (section 6.12) it is omitted.

**Every screen MUST contain exactly one `textport` node.** The textport is the
player's own text pane, and a client MUST draw it on every screen.

**Units.** `size`, `gap` and `pad` are abstract. On a graphical client, one unit
is one pixel on a 1200-unit-wide base layout, scaled to the window. On a cell
client, one unit is one eighth of a cell width and one sixteenth of a cell height.

### 6.3 Variants

A variant is a `<variant>` element inside a node, or a separate layout view for a
class (section 7.3). It has the same `id` as the node it replaces, and a `class`
attribute. The client chooses the variant that matches its classes (section 6.12).

- **One layout, several classes.** The same document works for each class; the
  client maps the widgets it has.
- **Separate layouts.** Where a class needs a different arrangement (a `cell`
  screen cannot hold a large graphic), the package provides a separate layout view
  for that class, with the same screen ids.

### 6.4 The core widget vocabulary, version 1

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
draw falls back as section 6.5 says.

Optional widgets, which a client MAY draw and MUST list in `GNext.Core.Client.widgets`
if it does: `joystick` (two axes and a throttle), `radar` (contacts around a
point), `lights`, `viewscreen` (a forward view of the contacts in a place, section 6.18).
Packages that depend on an optional widget MUST give it a fallback.

**Game-specific widgets are not part of this vocabulary.** A package that needs
one defines it in its own package, under a name in its own namespace, and gives
it a fallback to core widgets.

### 6.5 Fallbacks

For a node whose `widget` the client does not draw, the client tries each name
in `fallback` in order, with the same `props` and `bind`. If none is drawn, the
node is replaced by its text rendering: a `label` with the node's `label` text,
or nothing if it has none. A client MUST NOT fail a layout because a widget is
missing.

### 6.6 Actions

An `on` action is one of:

- `cmd {verb, args}`: send a `GNext.Cmd`. The client MUST show the player what
  is sent if the verb is mutating (section 5.2).
- `set {path, to}`: set a value in the client's own UI state.
- `sound {cue}`: play a sound, if the client plays sounds.

A widget emits an event. It does not send a command by itself. The node's `on`
decides what happens, so the layout stays in control of which verbs a widget can
reach.

### 6.7 Keyboard operation

A client MUST let the player operate every control of a layout from the keyboard.
A widget's `key` property names the letter that selects it.

### 6.8 Panel lists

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

Panels are drawn as frames (section 6.9) when the client supports frames. A
client without frames draws the panel list as plain text, as described in
section 6.1.

### 6.9 Frames: paneling (adopted from Mudstd.Frame)

Frames are the windows of a layout. GMCP+ adopts the `Mudstd.Frame` package
(see the [Frame page](https://mudstandards.org/gmcp/mudstandards_frame)) as its
paneling mechanism, with these changes:

1. **Names.** Messages use TitleCase under `GNext.Frame.*`, per section 2.4. The
   field names and value sets are unchanged, so a client that implements
   `Mudstd.Frame` already knows most of them.
2. **Content kinds.** `terminal` and `image` only. `webview` is removed. A web
   view would need its own specification, with a permission the player grants,
   and no server-supplied headers (section 8).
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
draws the same regions inline, or as a panel list (section 6.8).

**Fallback.** A client that cannot draw a frame type falls back to `tab` of the
main area, or drops the frame. Either way the main text pane stays complete. A
server MUST NOT send information only to a frame that the main text does not
also carry. Frames are for presentation, not for information the player needs.

**Security.** Frames do not change the rules of section 8. A `terminal` frame is
text, and its ANSI is limited to the client's colour depth. An `image` URL is
fetched only under section 7.9, and a client MUST NOT send credentials with it.

---

### 6.10 The standard library (cairn)

Packages written against GMCP+ need a common set of presentation functions. For
interoperability, the suggested set is the **cairn** library, in the way the C
standard library is the common library for C programs. cairn is a suggestion. A
client is not required to use it.

- **Interface.** cairn's modules are specified by version: the core widget
  vocabulary (section 6.4), the frame and panel calls (sections 6.8 and 6.9), and
  the helpers a package needs to draw a layout. A cairn version fixes the names,
  arguments and behaviour of every module it contains.
- **Suggested use.** We suggest that every client use cairn. Clients that use it,
  and ports of it, behave the same way, so packages work across them.
- **Porting.** A client on any platform SHOULD port cairn's interface to its own
  drawing code, so that packages behave the same across clients. A port keeps the
  module names, arguments and behaviour of the interface version. It draws each
  widget with the platform's own code. Ports differ in how they draw, not in what
  they do.
- **Host ABI.** A port binds to that client's own host ABI (section 7.10), the
  client's internal interface for libraries. A port declares the ABI version it was
  built against, and the client resolves it as in section 7.10. A client's ABI is its
  own.
- **Requirement on a client.** A client is not required to provide cairn. A client
  that claims a feature set (section 6.11) MUST implement that feature set's
  interface as this section specifies, whatever library it uses. A client that does
  not claim a feature set MUST still meet section 6.5 (fallbacks) and report every
  widget it cannot draw (section 7.11).
- **Requirement on a package.** A package that needs cairn declares it, and the
  client resolves it under section 7.10. A client that cannot resolve it refuses the
  package, or runs the package on its fallbacks where the library is optional.

The name cairn is informative. A client needs the interface, and the requirement is on
the interface it claims, not on the name.

### 6.11 Feature sets and partial implementations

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
   at all, and reports the widgets it cannot draw (section 7.11).
2. **Declared, not assumed.** An implementation declares its feature sets in its
   library record (section 7.10). It MUST NOT declare a feature set it does not
   fully implement.
3. **Any subset is conforming.** A client MAY implement any subset of feature sets.
   A client that draws layouts but not panels declares `layout` and `widgets`, and
   nothing else.
4. **Verified.** The conformance suite (open question O7) tests each feature set. A
   client that declares a feature set and fails its tests is not conforming for
   that feature set, and MUST stop declaring it.

Example: a client that draws layouts and widgets, but has no panel or frame drawing,
declares `layout` and `widgets`. A package that needs panels declares them optional,
and the package's text panel list (section 6.8) is what that client shows.

### 6.12 Device switches and view targeting

A layout or a package changes for a client only through the rules below.

**Switches.** `<when>` and `<variant>` are evaluated against the client's
capabilities. A `<when>` test may combine:

- `class`: `graphical`, `cell` or `text` (section 6.1).
- `color`: the least colour tier the client must have, from `mono`, `ansi16`,
  `ansi256` or `truecolor` (section 6.14). The client's answer comes from telnet (section 3.2).
- `above` and `below`: the width in cells.
- `feature`: a cairn feature set the client declares (section 6.11).

A `<when>` element contains the content that applies while its test is true. A
`<variant>` element is an alternative for a class, used in place of the default
content of its parent node.

```xml
<gauge id="hull" value="{@Space.Damage.Stat:hull.cur}" max="{@Space.Damage.Stat:hull.max}">
  <when class="cell" below="80c" label="H"/>
  <variant class="cell" style="blocks"/>
</gauge>
```

**Audience.** A layout alternative inside a view (section 7.3) declares its `audience`:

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
3. The text panel list (section 6.8), if the package has one.
4. Otherwise the view is not shown, and the client reports it (section 7.11).

Inside a layout, `<when>` and `<variant>` are evaluated the same way: the first that
matches is used, and content with no switch applies to every client.

**Predefined widget sets.** A `<layout>` alternative with `kind="widgets"` is a fixed
set of core widgets, with bindings, for a client that wants panels and not the full
layout. It is a complete alternative of its view, written in the same XML as any
layout (section 6.2), and it is matched like any other alternative (section 6.14).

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
(section 6.14). Widget sets are predefined in the package. The server does not
generate them.

### 6.13 The text comes first (client requirements)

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
   titles (section 6.8). They are restored when the control is toggled back. Toggling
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


### 6.14 Serving layouts by capability

A layout targets a capability profile. The profile is built from four tiers:
**class**, **colour**, **width** and **feature sets**.

**Class (section 6.1).** `graphical`, `cell` or `text`.

**Colour tiers.** Telnet reports colour (section 3.2). The tiers are, from lowest:

| Tier | Meaning | Source |
|---|---|---|
| `mono` | No colour. Emphasis by weight, case and symbols only. | No colour bit in the telnet answer. |
| `ansi16` | The 16 ANSI colours. | The ANSI bit, without the 256 bit. |
| `ansi256` | The 256-colour palette. | The 256-colour bit, without the truecolor bit. |
| `truecolor` | 24-bit colour. | The truecolor bit. |

A graphical client reports the `truecolor` tier, because it draws its own colour.
A client that reports more than one tier is treated as having the highest.

**Width.** The number of cells across, from the telnet window size (NAWS). `width`
tests use `above` and `below` (section 6.12).

**Feature sets.** The cairn feature sets the client declares (section 6.11).

**Requirements.** A view's `requires` (section 7.3), and a `<when>` test (section
6.12), are lists of tokens. A token is a class (`graphical`, `cell`, `text`), a colour
tier (`mono`, `ansi16`, `ansi256`, `truecolor`), or a feature set name. A colour
token means **at least that tier**. A client meets a list when it meets every token.
For example, `requires="cell ansi256 widgets"` is a cell client with at least 256
colours that declares the `widgets` feature set.

**Choosing a view (normative).** For each screen or panel, the client considers the
views that match it, and uses the most specific one. A view is more specific when
it lists more tokens. Views with the same number of tokens are tried in document
order. A view with `audience="client"` (section 6.12) is tried first.

**Player setting `layout_mode`.** The client provides `layout_mode`, which answers the
player's question: do they want an immersive environment or a widget environment? It is
the default for a place the player has not chosen for before (section 4.5, rule 7).
The values are `immersive` (the default) and `widgets`. In `widgets` mode the client
offers the widget presentation first. The player can change it at any time, and the
choice is remembered per place.

**Views and alternatives.** A view is a named unit: a `<view name="...">` holds one or
more `<layout>` alternatives, each with its own `requires` (section 7.3). A request names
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
The rest are covered by the floor and the fallbacks (section 6.5).

**Encoding.** Character encoding is not a tier. A client that cannot render UTF-8
receives the text in its encoding (section 3.2), and a package uses only the
characters the floor view names.

### 6.15 Widget catalogue and per-widget choice

A package MAY offer a **widget catalogue**: a list of individual widgets the player can
choose from, such as a contact list, a power display or a hull gauge. The catalogue is
declared in `package.xml` by `<widgets file="..."/>` (section 7.3).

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

A widget-set alternative (section 6.12) takes the catalogue with `<use ref="*"/>`, or
lists single widgets with `<use ref="id"/>`.

**Rules (normative).**

1. **The player chooses.** The client MUST provide a choice list for each package with a
   catalogue. It shows each widget's `name`, grouped by `group`, with the `default` as the
   starting state. The player can change the choice at any time.
2. **Only the chosen widgets are drawn.** A client MUST NOT draw a catalogue widget the
   player has not chosen. A package cannot force a widget on.
3. **Placement.** The client places the chosen widgets with its own layout system, as for
   any widget set (section 6.12).
4. **Missing data.** A chosen widget whose data is not available shows its label and
   nothing else. It is not an error.
5. **Stored per player.** The choices are kept per package and per player, across
   sessions.

### 6.16 Presentations of a view

A **presentation** is one way of showing a view to the player. A view offers presentations
from its alternatives (section 7.3), and the client offers the ones that match it:

| Presentation | Made from | Matches when |
|---|---|---|
| **Immersive** | A `<layout>` alternative with `kind="layout"` (the default kind). | Its `requires` are met. |
| **Widgets** | A `<layout kind="widgets">` alternative, with the player's catalogue choice (section 6.15). | Its `requires` are met. |

The client offers every presentation that matches (section 6.18), and the player
chooses one. Where one view has several immersive alternatives, the one with the most
specific match is the presentation offered for that class (section 6.14). The text
presentation is always available: it is the textport with the panel list (section 6.8).

---

### 6.17 Animation

Animation is presentation. It never changes game data, and it never holds back a data
message. A package declares animations in its layout and in its scripts. The tweening
and the effects come from cairn's `animation` feature set (section 6.11). A package
ships no tween code of its own.

**Kinds.**

- **Effects.** The standard effects of section 6.2 (`sweep`, `pulse`, `blink`, `scan`,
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
| `on` | The trigger. For a transition: `show`, `hide`, `change` (the node's bound value changed), `event:<type>` (a `GNext.Event` of that type, section 4.3), or `expand` or `shrink` for the textport. For a state: `hover`, `down`, `focus`, `selected`. Several triggers are separated by `\|`. An `<animate>` may also take `on` and `for` (its duration in ms) for a one-shot effect. |
| `to`, `from` | Property values, as `name:value` pairs separated by commas. `from` defaults to the current value. |
| `ms` | Duration in milliseconds, 0 to 5000. Default 200. |
| `ease` | An easing from the vocabulary below. Default `outCubic`. |
| `delay` | Milliseconds before the transition starts. Default 0. |
| `loop` | Repeat count, or `-1` for ever. Default 0. |
| `yoyo` | `true` to run back and forth on each loop. Default `false`. |

**Animatable properties (version 1).** `x`, `y`, `w`, `h`, `opacity`, `scale` (both axes),
`scaleX`, `scaleY`, `rotation`, `fill`, `stroke`, `glow`. A transition that names any other
property is refused at load and reported (section 7.11).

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
later cairn version, is refused at load and reported (section 7.11). It is never replaced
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
point (section 7.4). They run in the package's sandbox like any other code-behind.

**How cairn introduces them.**

- The `animation` feature set is part of cairn. A client that claims it provides the
  `cairn.anim` calls, the six effects, the properties and the whole easing vocabulary
  above. It claims the set only if it provides all of them (section 6.11, rule 1). A package
  that uses transitions, states or effects declares `animation` in its requirements. It
  names no library.
- A package cannot add an effect kind, an easing or an animatable property. Those come
  from a later cairn version, or from an optional library the package declares for each
  entry (section 7.10).
- A client that does not claim `animation` does not draw these declarations. A transition
  or state shows its end state at once, and an effect is not drawn. The client reports
  each one under section 7.11. The fallbacks of the node still apply (section 6.5).

**Rules (normative).**

1. **Reduced motion.** Under reduced motion (section 6.13), every transition and state
   completes at once. Effects keep their `period` times 4 and are not drawn with
   `flicker`, `blink` or `scan`.
2. **The text is the client's.** A package may not change the timing of the textport, the
   LOG control or the screen-off key (section 6.13). A transition on the textport (for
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


### 6.18 Routes, regions and reads

A **route** maps a place (section 4.5) to a view. Routes are declared in the package
(section 7.3):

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
   (section 4.5).
2. **Regions.** A route names a `region`, which defaults to `main`. A region shows one
   view at a time. Different regions show at the same time, so a `chrome` region can show
   the ship's frame, alert pill and notice row alongside a `main` view.
3. **Specificity.** When several routes match one region, the most specific wins. A route
   with an `id` beats one without. Then the higher `priority` wins. Then document order.
4. **Removal is implicit.** When no place matches a route, its view is not shown. Nothing
   is sent to remove it.
5. **Views.** A route names a view of the package. The alternative is chosen by section
   6.14 and the presentation by section 6.16.
6. **No match.** With no route matching in any region, only the textport is shown.
7. **Reads.** A view declares, in `reads`, the data packages its bindings use, as a
   space-separated list. The client subscribes to them (section 4.1) when the view is
   shown, and releases them when it is hidden. A package the view does not declare is not
   subscribed for that view.
8. **Viewscreen.** A `viewscreen` widget (section 6.4) shows the contacts of the data
   package its view reads, while it is on screen. The events of a place, such as sightings
   and hails, reach the client whether or not a viewscreen is on screen (section 4.3).
9. **Ship chrome is a view.** The ship's frame, alert pill and notice row are an ordinary
   view in a `chrome` region, routed from `kind="ship"`. They need no separate mechanism.

### 6.19 Looks and theme packages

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
other (sections 7.9 and 7.13), and it needs only the consent the player gives packages.
It is fetched when first chosen, not at login.

If a suggested or chosen look is not available, the default is used and the client reports
`missing_theme` under section 7.11. Nothing fails.

---

## 7. Packages

### 7.1 Archive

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

### 7.2 Limits

A client MUST enforce these limits and MUST reject the whole package if any is
exceeded:

| Item | Limit |
|---|---|
| Archive size | 4 MiB, or lower if the server says so. |
| Unpacked total | 16 MiB. The ratio to the archive is at most 20. The zstd window is at most 8 MiB. |
| Files | 512. |
| One script module | 2 MiB. |
| Running packages per connection | 8. |

### 7.3 package.xml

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
  <permission name="fs.read" reason="Save your window layout"/>
</package>
```

| Element | Meaning |
|---|---|
| `package` `id`, `version`, `format` | Identity. `id` matches `[a-z0-9][a-z0-9._-]{0,63}`. `version` is semver. `format` is `1`. |
| `title` | Display name. |
| `publisher` | Optional. Name and signing key. |
| `requires` | The GNext edition and API version needed, and the features that MUST be present for the whole package. Libraries are declared by each entry point (section 7.4), not here. |
| `entries` | The script entry points, in order of preference, each with `lang`, `file`, `requires` and `priority` (section 7.4). |
| `subscribe` | Data packages the package needs while it runs. |
| `widgets` | Optional. The widget catalogue, in a file of its own (section 6.15). |
| `views` | The views the package offers. A `<view>` may give `reads`, the data packages its layouts read (section 6.18). Each `<view name>` holds `<layout>` alternatives. A `<layout>` has a `file` (or inline content), an `audience` (`all` or `client`), `requires` (tokens, section 6.14), and `for` when the audience is one client (section 6.12). A `kind` of `widgets` marks a predefined widget set. |
| `panels` | The panel list (section 6.8). |
| `routes` | Optional. The routes that map places to views (section 6.18). |
| `permission` | A capability the package asks for. See section 8.3. |

A client MUST reject a package whose `package.xml` is not well-formed, whose
`id` and `version` differ from the values the server announced, or whose
`requires` it cannot meet. Unknown elements and attributes MUST be ignored.

### 7.4 Entry points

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
| `file` | The entry file, a module in the package (section 7.1). |
| `requires` | Tokens, as in section 6.14: classes, colour tiers and feature sets. Optional; no tokens means any client. |
| `priority` | The order of preference. Lower runs first. Ties are broken by document order. |

An entry may declare the libraries it needs, as `<library>` children (section 7.10).
Those requirements belong to that entry only. A client that runs a different entry
does not need to meet them.

**Choosing an entry (normative).**

1. A client keeps the entries whose `lang` it can run and whose `requires` it meets.
2. From those, it keeps the entries whose `<library>` requirements it can resolve
   (section 7.10). An entry with no `<library>` children always passes this step.
3. From those, it takes the entry with the lowest `priority`.
4. It verifies that entry under section 7.7, and runs it.

**Exactly one entry runs.** A package runs one entry. The client does not run the
other entries. This replaces the earlier rule that a package with both languages
ran both entries.

**No entry matches.** The package still runs its layouts, which need no code, unless
the layouts themselves need a library, and then the package is refused. The client
reports that the code was not run (section 7.11, reason `not_implemented`).

**Shared modules.** Modules that more than one entry imports are part of the package
and are verified with it (section 7.7). An entry imports a module by its relative
path.

### 7.5 Terminal capability variants

A layout adapts to the client's classes inside the layout, with `<when>` and
`<variant>` (section 6.12). A package MAY also offer separate views per class: a
`layout` view for `graphical` clients and a `widgets` view for `text` clients, each
with its own `requires`. The client uses the view that matches it (section 6.12).

A package with one layout that every class may draw MUST mark that view
`audience="all"` and give fallbacks for every widget a class cannot draw
(section 6.5).

### 7.6 Signing and pinning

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

### 7.7 Verification

A client MUST verify, in order: the hash, the size, the signature if present, the
archive limits, `package.xml`, and every script before it runs. Any failure
rejects the whole package. A previously installed version keeps running.

### 7.8 Upgrade and rollback

A package upgrade is fetched and verified while the old version runs. At an idle
point the old version stops, and the new version starts with no in-memory state.
Packages keep what they need in their own storage.

The client keeps the previous version. If the new version fails to load, or
raises errors repeatedly in its first minute, the client reverts and reports the
failure.

### 7.9 Delivery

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

### 7.10 Library requirements and resolution

An entry point declares the libraries it needs, as `<library>` children of its
`<entry>` (section 7.4). A package's requirements are the sum of its entries'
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
| `feature` | Optional child elements naming feature sets the package needs from the library (section 6.11), with a `version` and an `optional` flag of their own. |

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
   library package is verified, pinned and signed under section 7.6.
3. If the only matching library declares a host ABI the client does not implement,
   the client MUST NOT load it. It reports the library as `abi_mismatch`.
4. If no library meets a required (non-optional) requirement of an entry, the client
   MUST NOT run that entry. It tries the next entry (section 7.4). If no entry can run,
   the package is refused with `GNext.Package.State {state: "refused", reason:
   "missing_library"}`, unless its layouts need no code. An optional library that is
   missing is not an error.

The client chooses the library. A package MUST NOT name a library file, a URL or a
host ABI version. It names only the `id`, `lang`, `version` range and the feature sets
it needs.

**Features.** An implementation satisfies a requirement only if it declares every
feature the package names as required, at a compatible version (section 6.11). A
missing optional feature is not an error: the package runs and uses the fallbacks
for that feature. If the installed implementation lacks a required feature, the
client looks for another implementation that has it (step 2). If none does, the
package is refused with `missing_feature`.

### 7.11 Reporting what a client cannot do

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

### 7.12 Script contract

Every script entry is written against this section. It uses only the standard language
and the core API below. cairn is optional and never needed to write an entry: it is for
drawing and advanced helpers, and it is declared per entry (section 7.10).

**Languages (normative).**

- **JavaScript.** ECMAScript 2020 as the sandbox provides it. Modules are the package's
  own files, imported by relative path. There is no `eval`, no `Function` constructor,
  no dynamic `import()`, no network, and no file access. Timers are `api.timer` only.
- **Lua.** Lua 5.4 with the `base` (minus `load`, `loadfile`, `dofile`), `string`,
  `table`, `math`, `utf8` and `coroutine` libraries. There is no `os`, `io`, `debug`
  or `package`. `require` loads the package's own files by relative path.

**The entry.** An entry is one module of the package (section 7.4). The client loads it
once per activation and runs its top level. The entry MAY export:

- `start(api)`, called once after load, with the core API below. Optional.
- Any function a layout names (`on-change`, `on-finish`, `{fn:name}`, `when`). A layout
  naming a function the entry does not export is reported under section 7.11, reason
  `missing_function`, and the node shows its fallback.

Other exports are private to the package.

**Calling conventions (normative).**

| Named in | Called as | Returns |
|---|---|---|
| `{fn:name}` in an attribute | `fn(data)` | The value the attribute takes. |
| `when="{fn:name}"` | `fn(data)` | `true` or `false`. |
| `on-change="fn"` | `fn(node, {from, to})` | Nothing. |
| `on-finish="fn"` | `fn(transition)` | Nothing. |
| `api.on(...)` listener | see the core API | Nothing. |

`data` is the snapshot of every package the layout's screen reads, as one object keyed
by package name: `data["Space.Nav"].heading`. A package the layout did not subscribe to
is absent. Keys are the TitleCase package names exactly (section 2.4).

**The core API.** The `api` object is the same in both languages. In JavaScript it is
`api.on(...)`. In Lua it is `api:on(...)`. The names are identical.

| Call | Does |
|---|---|
| `api.data(pkg)` | The current snapshot of a subscribed package, or `nil` if it has none yet. |
| `api.on("data", pkg, fn)` | Calls `fn(doc, patch)` after each update of `pkg`. `doc` is the full snapshot; `patch` is the change that was applied, or `nil` for a snapshot. Returns a handle. |
| `api.on("event", type, fn)` | Calls `fn(ev)` for each `GNext.Event` of that type. `type` may be `"*"` for all. `ev` has `type`, `level`, `text`, `data` and `t`. Returns a handle. |
| `api.off(handle)` | Removes a listener or timer. |
| `api.subscribe(pkg, opts)`, `api.unsubscribe(pkg)` | Asks for or stops a data package. Only packages listed in the package's `<subscribe>` elements (section 7.3) may be asked for; anything else is refused. `opts` takes `rate_ms`. |
| `api.send(verb, args, fn)` | Sends a `GNext.Cmd` (section 5). `fn(reply)` is called with the `GNext.Cmd.Reply`. Returns the command `id`. |
| `api.timer(ms, fn)` | Calls `fn()` once after `ms` milliseconds, at least 50. Returns a handle. |
| `api.log(level, text)` | Writes to the client's DevTools log, under the package's name. `level` is `info`, `warn` or `error`. |

Rules for the core API (normative):

1. **One thread.** A package's callbacks run one at a time, in order, on one thread.
   A callback MUST NOT block; `api.send` and `api.subscribe` return at once.
2. **Commands are the player's verbs.** `api.send` sends only what the player could
   type. It cannot send a message the protocol defines for the client alone.
3. **Subscriptions are declared.** A package that asks for a package it did not declare
   is refused (`not_subscribable`, section 4.1).
4. **Errors stay local.** An error in a callback is logged with `api.log`, and that
   callback is not called again for the same update. Three errors in ten seconds from
   one callback disable it and report it under section 7.11.
5. **Limits.** A callback has a time budget of 50 ms. A callback over budget is stopped,
   counted as an error (rule 4), and reported. Memory is within the package's limits
   (section 7.2). A timer below 50 ms is refused.

**Core and cairn.** Everything in this section is core. A package that declares cairn
(section 7.10) may use cairn's calls in addition, such as `cairn.anim` (section 6.17)
and the drawing helpers. A cairn call is never needed for `start`, for a hook, or for
the core API, and a client that cannot resolve cairn still runs the core API.

---

### 7.13 Caching

A client keeps every package it has verified, and it reuses them. It does not download a
package again because a session began, a connection was made, or a game was revisited.

**Rules (normative).**

1. **Key.** A cached archive is keyed by origin, `sha256` and package `id`. Two archives
   with the same `sha256` are the same bytes, so the key is exact. The address of a
   cached archive is its hash (section 7.9), so a cached file can never be stale.
2. **Reuse before fetch.** Before fetching, a client checks the cache for the offer's
   `sha256`. A hit is verified again (section 7.7) and used. A client MUST NOT fetch an
   archive it already holds under that hash.
3. **No conditional refetch.** An archive at a hash address is never revalidated. A
   client MAY revalidate an optional listing (`index.json`, or the welcome's `packages`)
   with a conditional request. It MUST NOT re-download an archive because the listing
   was revalidated.
4. **Verify on every use.** The hash and the signature are checked when a package is
   loaded from the cache, not only when it was first fetched. A cached archive that
   fails either check is deleted and reported under section 7.11, and the client fetches
   a fresh copy.
5. **Start without the network.** A client starts a package from its cache when the
   package is pinned (section 7.6) and the cache holds its `sha256`. It does not wait
   for the server to offer it again.
6. **Eviction.** A client MUST NOT evict a package that is running, or that is pinned by
   an installed package. Otherwise it evicts least recently used archives, within a size
   limit the player can set. Evicted packages are fetched again when offered.
7. **Per origin.** Archives from different origins are kept apart, so a package from one
   game cannot satisfy a request from another.
8. **Location.** The cache is in the client's own user data folder, never in a package
   folder, and never shared across players on the same machine.

---

### 7.14 Upload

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

### 7.15 Validation

A package is valid when it passes both of these:

1. **Structure.** Its XML files match the published schemas (open question O4). The schemas
   check element names, attribute names, types and required attributes, for `package.xml`,
   layouts, routes, sound maps and widget catalogues.
2. **Rules.** The checks that a schema cannot express, run by `wpmupkg check`:
   - every `ref` in a layout names a node or a group of its `<art>` file;
   - every `{fn:name}`, `on-change`, `on-finish` and `when` names a function the entry exports;
   - every easing and animatable property is in the version-1 vocabulary (section 6.17);
   - no `after` cycle, and no transition over the limits (section 6.17, rule 5);
   - every `reads` package and every `<subscribe>` package exists;
   - every route names a view the package offers;
   - every sound file exists, and fits the limits of section 14.3;
   - a theme package has no code (section 6.19);
   - every entry's library requirements can be written as caret ranges (section 7.10).

A client refuses a package that fails either check, under section 7.11.

---

## 8. Security

### 8.1 Threats

The main threats are a hostile game sending code, a hostile package taking over the
client, a package reading the player's files, and a server flooding the client.

### 8.2 Rules

- No executable content arrives in a message. The only code a client runs is
  script entry points in verified packages (section 7).
- A client MUST NOT accept bytecode, native code, shaders, WebAssembly, or any
  plugin, from any source.
- A script runs with only the rights the player has granted. Anything beyond the
  sandbox is requested once, with a reason.
- Packages stay in their sandbox. A package MUST NOT change another package's
  state, or the client's own settings, except through an API it was granted.
- Inputs from the server are validated. A client MUST enforce the limits in
  sections 2.2 and 7.2, and MUST drop a message it cannot parse.

### 8.3 Permissions

A package declares the permissions it needs in `package.xml`. The client asks
the player once, with the reason, the first time the package needs one. A
permission is never granted silently, and it is remembered per package and per
signing key.

Permissions are named as `scope.action`, for example `fs.read`, `net.fetch`,
`store.write`. A client MUST refuse a permission it does not define.

### 8.4 Refused: web views

A server MUST NOT open a web view in the client, and no GMCP+ message carries a URL
that a client opens as a page. `Webview.Open` is refused, including its request
headers, which can carry credentials.

### 8.5 Hostile content

A client MUST treat a server's text, names and hints as text. A layout MUST NOT
be able to make a client run a command the player has not seen, if the verb is
mutating (section 5.2).

---

### 8.6 Trust and attestation

This section defines how a client decides whether a package may run code, and who may
say so. It defines the rules and the formats. It does not name the people or keys that
hold trust. Those are a matter for the trust programme, and they are set outside this
specification.

**Terms.**

- **Root.** A key a client has embedded. It signs intermediates and nothing else. Its
  holders keep it offline.
- **Intermediate.** A key the root has signed for a scope. It signs packages and
  attestations, and only within its scope.
- **Scope.** The package ids the intermediate may sign (a namespace such as `fspace-*`, or
  one publisher's ids), the attestations it may make, and an expiry.
- **Attestation.** A signed statement about a package. Two kinds are defined: `scanned`
  (the package passed the scanner, section 7.15, at a named scanner version) and `audited`
  (a named reviewer read the package and signed it).

**Trust states (normative).** A client decides the state of each script entry before it
runs it:

| State | Condition | Behaviour |
|---|---|---|
| **Trusted** | The package has a valid `audited` attestation in scope, or a valid `scanned` attestation, **and** the client claims the `sandbox` capability (section 3.2) | Runs without a prompt. |
| **Scanned, unjailed** | A valid `scanned` attestation, and the client does not claim `sandbox` | Runs only after the player's consent, recorded as pack consent (section 8.3). |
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
6. **Revocation.** The revocation list of section 7.6 applies to intermediates and to
   attestation keys, as it applies to publisher keys.
7. **Rotation.** An intermediate is replaced by a new one signed by the root, in the same
   way as a publisher key (section 7.6). An intermediate that is retired or compromised is
   revoked, and attestations it made after the revocation are not valid.
8. **Only the root is embedded.** A client embeds the roots it trusts and nothing else. The
   roots a client embeds are the only keys it trusts without a chain.
9. **Trust comes from the client that runs the code.** A client that does not enforce the
   sandbox cannot make a package trusted in the sense of the first row. Only the
   consent row applies to it.

**Scanner.** The scanner is distributed with the trust programme. Its rules are the ones
of section 7.15, and its test cases are the escape tests of the conformance suite (open
question O7). A scanner pass is evidence of the rules, not a proof of the sandbox, so the
runtime sandbox is still required for the first row.

---

## 9. Compatibility

### 9.1 GMCP-only clients

A client that does not advertise `GNext.Core` sees only GMCP. A server MUST NOT
send any `GNext.*` message to a client that did not advertise it.

### 9.2 Packages from other lineages

A client MAY accept the Mudlet `Client.*` packages below as aliases. Each alias keeps
the meaning Mudlet gives it, and each is described here so an implementer does not need
Mudlet's own documentation.

**`Client.GUI`.** The server sends `Client.GUI {"version": 1, "url": "https://..."}`
after login. The client treats it as an offer to install a package:

1. The client fetches the URL under the rules of section 7.9 (`https`, and the game's
   origin unless the player allows another host).
2. If the archive is a `.gnpk` or `.wpk` package, it follows section 7: verification,
   pinning, and the player's consent.
3. If the archive is a Mudlet `.mpackage`, the client handles it under its own Mudlet
   compatibility path. That path is outside this specification.
4. The `version` value is informational. The package's own version, in `package.xml`,
   governs pinning.
5. The client MUST ask the player before it fetches an offer, once per origin.

**`Client.Media`.** Media files played by URL, as in Mudlet's standard. The messages
are:

| Message | Meaning |
|---|---|
| `Client.Media.Default {"url": "https://.../"}` | The base URL for media files. The URL ends in `/`. |
| `Client.Media.Load {"name": "file.mp3", "url"?: "https://.../"}` | Cache a file. `name` may include a folder, such as `weather/lightning.mp3`. |
| `Client.Media.Play {...}` | Play a file. See the fields below. |
| `Client.Media.Stop {...}` | Stop media. See the fields below. |

`Client.Media.Stop` stops media. An empty body stops all media. Otherwise it stops
the media that match the fields given:

| Field | Meaning |
|---|---|
| `name` | Stop the media with this file name. |
| `type` | Stop media of this type: `sound`, `music` or `video`. |
| `tag` | Stop media with this tag. |
| `priority` | Stop media whose priority is less than or equal to this value (1 to 100). |
| `key` | Stop the media with this key. |
| `fadeaway` | Fade out over this many milliseconds from the current position, then stop. |
| `fadeout` | The fade-out duration, used when the playing media did not set one in `Client.Media.Play`. Default 5000 ms. |

`Client.Media.Play` fields:

| Field | Meaning |
|---|---|
| `name` | Required. The file name. |
| `url` | The base URL, if not set by `Client.Media.Default` or `Load`. |
| `type` | `sound` (default), `music` or `video`. |
| `tag` | A category, such as `environment`. |
| `volume` | 1 to 100, default 50. Relative to the player's own volume. |
| `fadein`, `fadeout` | Milliseconds. |
| `start`, `finish` | Milliseconds. The part of the file to play. |
| `loops` | How many times to play. |
| `priority` | The order in which media plays when several are requested. |
| `continue` | Whether a new file continues the previous one. |
| `key` | A handle, used to stop or replace the playing media. |
| `caption` | Text to show the player. |

`Client.Media` is separate from `GNext.Sound` (section 14.3). It is not subject to the
category and event rules, but a client SHOULD route it through the master volume and
mute, as section 14.3 says.

Each alias is documented here with its source before it is implemented.

### 9.3 Unknown packages

A client MUST ignore a package it does not know, as GMCP requires. It MUST NOT
disconnect or report an error to the player for an unknown package.

---

## 10. Conformance

There are four levels. A client states which it meets.

| Level | Requires |
|---|---|
| 0: GMCP | Section 2. |
| 1: GNext core | Level 0, plus section 3 (handshake) and section 4 (subscriptions and events). |
| 2: GNext commands | Level 1, plus section 5 (commands). |
| 3: GNext presentation | Level 2, plus section 6 (layout, routes and looks) and section 7 (packages, scripts and caching), and the security rules of section 8. |

A client's presentation claim is also made per feature set of cairn (section 6.11). A claim of level 3 requires the feature sets `layout` and `widgets`. Other feature sets may be claimed separately.

Within level 3, three feature sets are claimed separately: `layout` and `widgets` (section 6.11), and `animation` (section 6.17). A client claims `animation` only if it provides the whole of section 6.17. The script contract (section 7.12) and caching (section 7.13) are part of level 3, and each has its own test cases in the conformance set. A conformance test set will accompany the specification (open question O7).

---

## 11. Versioning and evolution

- **Editions.** `GNext.Core` carries the edition number. This specification is
  edition `1`.
- **Features.** Each `GNext.*` package has its own version. A feature changes
  version when its message formats change in a way that breaks a client.
- **Additive changes.** A new field or a new package is allowed within a version.
  A client MUST ignore fields it does not know.
- **Deprecation.** A deprecated feature is marked in the specification for at
  least one edition before it is removed.
- **Names.** A GNext name is never reused with a different meaning.

---

## 12. Open questions

- **O1. JSON key case.** Lowercase keys (proposed), or another form? See 2.4. Open.
- **O2. `Client.GUI`.** Closed. The mapping is in section 9.2.
- **O3. Registry format.** The package registry is separate from this specification. Its format is JSON or XML, and this is not yet decided. This specification does not define it.
- **O4. Manifest and layout schema.** `package.xml` and layout files are XML. The XSD for both is normative and is the next deliverable. Until it is published, the examples define the grammar.
- **O5. Core widget list.** Whether the 11 core widgets in section 6.4 are the right set for version 1.
- **O6. Expression language.** Closed. Version 1 has no expression language. Data paths in `bind` and `show_if` only; computation belongs in the package's script.
- **O7. Conformance suite.** Who maintains it, and where it lives.
- **O8. Overlapping mudstandards packages.** `Char.Login` and `Client.Typing` are embedded (section 14). `Discord` and `Overland` are not embedded, because packages can declare what they need. `Mudstd.Frame` is adopted (section 6.9). `Webview.Open` is refused (section 8). Still open: `Mudstd.Resources.*` (whether its definitions become the shared metadata for bars and gauges), `Mudstd.Dialog.*` (dialogue topics, which carry typed commands), and `Loci.Menu` and `Loci.Hotkey` (which overlap with the command catalogue).

---

## Decided

- **2026-12-05.** Layouts and manifests are XML. Wire messages, the registry and package data stay JSON.
- **2026-12-05.** Device switches and view targeting are capability-first. A client-specific switch or view is permitted only where capabilities cannot tell clients apart, and must have a capability-based fallback.
- **2026-12-05.** Data integrity (the counter `q`, section 4.2.1) is an optional feature, `GNext.Integrity`. Plain data messages (section 4.2) are the default.
- **2026-12-05.** cairn is the standard library. Partial implementations declare feature sets (section 6.11).
- **2026-12-05.** Subscriptions belong to a session, not to a player. A new session starts empty, and the welcome restores the client's state (section 4.1).
- **2026-12-05.** Packages are cached by origin and hash, verified on every load, and never refetched at an address they already have (section 7.13).
- **2026-12-05.** Trust is a chain from an embedded root, through scoped intermediates, to attestations (`scanned`, `audited`). Attestations decide whether the player is asked, never what the sandbox allows (section 8.6).
- **2026-12-05.** A client's state is `Player.Place`, a data package (section 4.5). Routes map places to views (section 6.18). The context stack and layout apply/clear messages are removed.
- **2026-12-05.** A look is chosen by the player, may be suggested by the game, and falls back to the default. Other looks are theme packages (section 6.19).
- **2026-12-05.** Viewscreen is a widget. Its detail is a subscription held while it is on screen (section 6.18).
- **2026-12-05.** Uploads follow the file-sharing model: the server decides and the client asks (section 7.14).
- **2026-12-05.** Script entries use only the standard language and the core API (section 7.12). cairn is optional and never required by an entry.
- **2026-12-05.** Animation is declared in the layout (`<transition>`, `<state>`, `<animate>`) and carried out by the cairn `animation` feature set through `cairn.anim`. Packages ship no tween code. Section 6.17.

## 14. Embedded packages

GMCP+ embeds the packages below. Each is defined here, not by reference, so a
client that implements GMCP+ implements them as written. Names are TitleCase, as
in section 2.4. Each one also accepts its mudstandards name as an alias.

### 14.1 Char.Login

Source: the Mudlet-hosted draft on [mudstandards.org](https://mudstandards.org/gmcp/char_login).
This is a draft in its source. GMCP+ takes its message shapes and adds the
security rules below. Where the source and these rules differ, these rules apply.

**Messages.**

| Message | Direction | Meaning |
|---|---|---|
| `Char.Login.Default {type, location?}` | server to client | The login methods the server supports, in order of preference. `type` is one or more of `password-credentials` and `oauth`. `location` is required for `oauth`. Sent after `Core.Supports.Set` lists `Char.Login 1`, or once telnet negotiation completes. |
| `Char.Login.Credentials {account?, password?}` | client to server | The character or account name, and the password. An empty object `{}` means the client does not know them. |
| `Char.Login.Result {success, message?}` | server to client | Whether the attempt worked. `success` may be a string for older drivers. `message` is required on failure. |

OAuth is not specified in this version. A server that offers `oauth` only SHOULD
also offer `password-credentials`.

**Security rules (normative).**

1. **Origin.** A client MUST send credentials only on the connection the player
   opened to that game. It MUST NOT send them to any other host, including a host
   named in `location`.
2. **Consent.** A client MUST NOT send credentials unless the player has either
   answered a prompt for this game, or saved them for this game in the client's
   settings. A server MUST NOT be able to trigger a login silently.
3. **Plaintext.** Before it sends a password on a connection without TLS, a
   client MUST warn the player and ask again.
4. **No retention in output.** A client MUST NOT echo a password, write it to a
   log, a transcript, scrollback or history, or show it in a notice. It MUST NOT
   place it in a `Char.Login.Result` display.
5. **No guessing.** A server MUST NOT request credentials it does not need. A
   client that has no credentials MUST answer with `Char.Login.Credentials {}`.
6. **Results are text.** A server MUST NOT put a password or a password hint in
   `message`.

### 14.2 Client.Typing

Source: the SharpMUSH proposal on [mudstandards.org](https://mudstandards.org/gmcp/client_typing).
GMCP+ takes the simple implementation, with the scope mechanism and Settings
from the proposal, and adopts the advanced implementation as optional.

**Scopes.** A player can type to a scope. `Client.Typing.Local` is the room, and
is the only scope every embedding server supports. A server MAY add others
(channels, a scene, the whole game), and lists each one in `Core.Supports`.

**Messages (simple implementation).**

| Message | Direction | Meaning |
|---|---|---|
| `Client.Typing.Settings {version?, repeat?, idle?}` | server to client | The server takes part. `repeat` is seconds between repeats while typing (default 10). `idle` is seconds without a keystroke before typing stops (default 10). |
| `Client.Typing.Local.Prefixes [..]` | server to client | Commands that count as typing in the room (for example `say` and `pose`). Without it, every line counts. |
| `Client.Typing.Local.State {state}` | client to server | The player started, is still, or stopped typing a line to the room. `state` is `started`, `still` or `stopped`. |
| `Client.Typing.Local.Event {player, state}` | server to client | Another player in the room started or stopped typing. |

The advanced implementation (`version` 2) adds scopes beyond the room, and the
`Listen` and `Pattern` commands from the proposal. A client that supports only
version 1 MUST still work with a server that offers version 2.

**Rules (normative).**

1. A client MUST NOT send `Client.Typing.Local.State` until it has received
   `Client.Typing.Settings` on this connection.
2. A server MUST NOT send a scope's messages to a client that did not list that
   scope.
3. **Privacy.** A client MUST send only the state. It MUST NOT send the text the
   player types, or any part of it, in any typing message.
4. The player controls whether typing indicators are sent, and whether the
   client shows them. The default is off for a new game.
5. A client MUST send `stopped` when the idle time passes, and when the player
   sends or cancels the line.

### 14.3 GNext.Sound

`GNext.Sound` is GMCP+'s semantic sound model. The server names an event; the
client decides what the event sounds like, from a sound map and the player's own
choices. The server never names a file. For the file-playback model that Mudlet
and MSP use, see `Client.Media` (section 9.2). The two are separate and both may
be used.

**Messages.**

| Message | Direction | Meaning |
|---|---|---|
| `GNext.Sound.Play {event or sound, key?, params?, volume?, pan?, priority?, loop?, fade_ms?, pack?}` | server to client | Play an event, or a named sound from the active sound pack. |
| `GNext.Sound.Stop {key? or event? or all?, fade_ms?}` | server to client | Stop sounds by key, by event, or all of them. |

- `event` is resolved through the client's sound map. `sound` names a sound in
  the active pack. At least one is required.
- `volume` (0 to 1) multiplies the player's volume. `pan` is -1 to 1.
  `priority` is 0 to 9; the default comes from the event table below.
- `key` (up to 32 characters) is a handle. Playing a key that is already playing
  **replaces** it, which is how an escalating sound works. A stop with a key or
  event may fade out, and then play the event's `on_stop` sound if the sound map
  defines one.
- `pack` names a sound pack other than the one the client uses now.

**Limits (normative).**

1. A client MUST support at least 16 simultaneous voices. When all are in use, it
   stops the lowest-priority voice (then the oldest), and drops a new event whose
   priority is below every playing voice.
2. A client MAY drop more than 20 `GNext.Sound.Play` messages per second.
3. A client MUST ignore `GNext.Sound.*` when the player has sound off.
4. A client MUST NOT keep sounds playing across a change of scope the
   server signals as ending them.

**Core event vocabulary.** Event names are lowercase, match
`^[a-z][a-z0-9_]{0,31}$`, and are grouped by category. Each category can be muted
by the player. The vocabulary below is generic: games with other needs define their
own events in their own namespace, with a fallback to the nearest core event.

| Category | Events (default priority) |
|---|---|
| `alert` | `alert` (8), `alert_off` (8), `warning` (8), `alarm` (9) |
| `weapon` | `fire` (6), `launch` (6) |
| `impact` | `hit` (6), `explosion` (8), `destroyed` (9) |
| `system` | `power_up` (5), `power_down` (5), `open` (3), `close` (3), `engage` (7), `disengage` (7) |
| `ambient` | `loop` (1), `travel` (3) |
| `ui` | `notify` (6), `select` (2), `confirm` (3), `error` (4) |

Parameters are numbers from 0 to 1 unless the event says otherwise. For example,
`impact.hit` takes `damage`, and a client scales its loudness and choice of sound
with it.

**Sound maps and packs.** A sound pack is a signed package (section 7) that
contains audio files and a sound map. The map links events to files, with
optional loop, volume, staging (a sound that changes over time) and variants. A
pack may include a synthesiser recipe for events it does not supply a file for.
Pack audio is limited to 60 seconds and 2 MiB per file, in Ogg or WAV.

**Player controls (normative).** The client MUST offer, at least:

- Master volume, and sound off.
- Volume and mute for each category.
- Per-event overrides, for example "never play `ui.select`".
- A choice of sound set (below), or none.

`volume` and `priority` in `GNext.Sound.Play` are advisory to these settings. The
player's choices win.

**Sound sets and the player's own files.** A client MAY let the player add their
own files for an event, in a local folder that is never part of a pack, never
uploaded, and never referenced by the server by file name. A sound set maps
events to file names inside that folder, and contains no audio. The client
resolves each event in this order: the player's file, then the pack's sample, then
the pack's recipe, then the terminal bell where the event asks for it, then
silence. A partly filled folder therefore works.

**Terminal fallback.** A client that cannot play sound ignores `GNext.Sound.*`. A
terminal client MAY ring the bell (`BEL`, 0x07) for an event marked as needing
attention, if the player has enabled it. It MUST NOT print sound messages as text.

**Sound map file.** A package that supplies sounds names them in `sounds/map.xml`:

```xml
<sounds format="1">
  <event name="alert.red"     file="sounds/red-alert.ogg" priority="8" volume="0.8"/>
  <event name="weapon.phaser" file="sounds/phaser.wav"    priority="5"/>
  <event name="ui.select"     file="sounds/click.ogg"     on_stop="ui.release"/>
</sounds>
```

- `name` is an event of the core vocabulary above, or an event in the package's own
  namespace (section 4.3).
- `file` is a path inside the package. The file is Ogg or WAV, and the limits above apply.
- `priority` and `volume` are optional. Without them the event's default applies.
- `on_stop` names the event whose sound plays when this one fades out.
- A file that is missing or fails to decode is reported under section 7.11. The event then
  falls back to the sound set's recipe, then to the terminal bell, then to silence.
- The player's own local sound folder is never referenced here (section 14.3).

**Client.Media compatibility.** A client that plays `Client.Media` SHOULD route
that playback through the same master volume and mute. `Client.Media` is not
subject to the category and event rules above.

---

## 13. Internal precursors

CMCP 0.2 and 0.3 were internal design work. They were never deployed, and they
are not external references. Their design documents are kept in the WaypointMU
repository, and GMCP+ takes lessons from them, not their wire names.

---

## Appendix A. Message catalogue

| Message | Direction | Section |
|---|---|---|
| `Core.Hello`, `Core.Supports.Set/Add/Remove`, `Core.Ping`, `Core.KeepAlive`, `Core.Goodbye` | both | 2.3 |
| `GNext.Core.Welcome` | server to client | 3.2 |
| `GNext.Core.Client` | client to server | 3.2 |
| `GNext.Subscribe`, `GNext.Unsubscribe`, `GNext.Subscribed` | both | 4.1 |
| `GNext.Resync` | client to server | 4.2 |
| `GNext.Event` | server to client | 4.3 |
| `GNext.Cmd`, `GNext.Cmd.Reply` | both | 5.1 |
| `GNext.Package.Offer`, `GNext.Package.State` | both | 7.9 |
| `GNext.Package.Upload`, `GNext.Package.Upload.Slot`, `GNext.Package.Upload.Deny`, `GNext.Package.Upload.Chunk` | both | 7.14 |
| `Player.Place` (a data package, subscribed with `GNext.Subscribe`; not a message of its own) | server to client, as data | 4.5 |
| `GNext.Frame.Support`, `GNext.Frame.Open`, `GNext.Frame.Close` | both | 6.9 |
| `GNext.Frame.Terminal`, `GNext.Frame.Image` | server to client | 6.9 |
| `GNext.Frame.Opened`, `GNext.Frame.Closed`, `GNext.Frame.Resized` | client to server | 6.9 |
| `Char.Login.Default`, `Char.Login.Credentials`, `Char.Login.Result` | both | 14.1 |
| `GNext.Support.Report` | client to server | 7.11 |
| `GNext.Sound.Play`, `GNext.Sound.Stop` | server to client | 14.3 |
| `Client.Typing.Settings`, `Client.Typing.Local.Prefixes`, `Client.Typing.Local.State`, `Client.Typing.Local.Event` | both | 14.2 |

## Appendix B. Relationship to the CMCP precursor

GMCP+ takes the following from CMCP 0.2 and 0.3, the internal precursor
protocols (section 13):

- The package-name rule (2.2), the framing rules (2.2), and the IAC rules.
- The data envelope, merge patches, and sequence rules (4.2).
- The command catalogue and error model (5).
- The layout document, the node model, and the core widget vocabulary, trimmed
  to generic widgets (6).
- The script package model: signing, pinning, verification, upgrade and rollback
  (7).
- The security model (8).

GMCP+ changes these:

- Precursor message names are replaced by `GNext.*` names. The precursor names are
  not part of GMCP+.
- The package manifest is `package.xml`, not JSON.
- The archive is `.gnpk` (`.wpk` is accepted as an alias), with `package.xml` as the first entry.
- Game-specific widgets and content packages are not part of the core vocabulary.

**Mapping from CMCP.** The table gives where each CMCP concept now lives.

| CMCP 0.2 | GMCP+ |
|---|---|
| `Cobra.Console` (ship, console, screen name) | A place of kind `console` in `Player.Place` (section 4.5). |
| `Cobra.Console` subscriptions and commands | The views' `reads` (section 6.18), and the verbs the player may type. |
| `Cobra.Context` (rooms, away teams, docking, missions) | Places of the game's own kinds (section 4.5). |
| `Cobra.Context.Close` | None. Hiding is local, and the game ends a place by changing `places`. |
| Layout pack, screen definition | A package view (section 7.3), routed from a place (section 6.18). |
| Theme pack | A theme package (section 6.19). |
| Theme chosen on the client, server suggests | The `look` setting and the `theme` suggestion (section 6.19). |
| `Cobra.Event` | `GNext.Event` (section 4.3). |
| Sound pack and era map | `GNext.Sound` and the sound map (section 14.3). |
| `Cobra.Welcome.assets` | `GNext.Core.Welcome.assets` (section 3.2). |
| `CobraFiles` upload | `GNext.Package.Upload` (section 7.14). |

## Appendix C. Lineage and sources

- **GMCP**, from its origins in ATCP and ATCP2 through to GMCP. See
  [references/README.md](references/README.md).
- **mudstandards.org**, the GMCP package index and the Core page. Used for the
  `Core` rules and the key-case question (O1).
- **Mudlet's packages**: `Client.GUI` is a candidate alias (section 9.2). `Client.Media` is kept as Mudlet's file-playback model.

## Appendix D. Registry of reason and error codes

| Code | Where | Meaning |
|---|---|---|
| `unknown_cmd` | `GNext.Cmd.Reply` | No such verb. |
| `bad_args` | `GNext.Cmd.Reply` | Arguments do not match the catalogue. |
| `not_available` | `GNext.Cmd.Reply` | The verb is not available in the current context. |
| `stale_epoch` | `GNext.Cmd.Reply` | The epoch does not match. |
| `rate_limited` | `GNext.Cmd.Reply` | Too many commands. |
| `denied` | `GNext.Cmd.Reply`, `GNext.Support.Report` | Refused by the game or the player. |
| `not_subscribable` | `GNext.Subscribed` | The package cannot be subscribed to. |
| `too_many_subs` | `GNext.Subscribed` | The `max_subs` limit is reached. |
| `no_such_package` | `GNext.Subscribed` | The package does not exist. |
| `unsupported_widget` | `GNext.Support.Report` | A widget the client does not draw. |
| `unsupported_frame_type` | `GNext.Support.Report` | A frame type the client does not draw. |
| `unsupported_content` | `GNext.Support.Report` | A frame content kind the client does not draw. |
| `missing_library` | `GNext.Package.State`, `GNext.Support.Report` | A required library cannot be resolved. |
| `missing_feature` | `GNext.Package.State`, `GNext.Support.Report` | A required feature set is not available. |
| `abi_mismatch` | `GNext.Support.Report` | A library binds to a host ABI the client does not implement. |
| `not_implemented` | `GNext.Support.Report` | Something the client does not implement. |
| `refused`, `running`, `failed` | `GNext.Package.State` | The outcome for a package. |
| `missing_function` | `GNext.Support.Report` | A layout names a function the entry does not export (section 7.12). |
| `unknown_easing` | `GNext.Support.Report` | An easing outside the version-1 vocabulary (section 6.17). |
| `unsupported_property` | `GNext.Support.Report` | A transition names a property that is not animatable (section 6.17). |
| `transition_cycle` | `GNext.Support.Report` | `after` references form a cycle (section 6.17). |
| `limit_exceeded` | `GNext.Support.Report` | A layout or callback is over a declared limit (sections 6.17 and 7.12). |
| `unsupported_animation` | `GNext.Support.Report` | The client does not claim the `animation` feature set (section 6.17). |
| `missing_theme` | `GNext.Support.Report` | A suggested or chosen look is not installed; the default is used (section 6.19). |
| `script_error` | `GNext.Support.Report` | A callback raised an error; it is logged and counted (section 7.12). |
| `callback_disabled` | `GNext.Support.Report` | A callback was disabled after three errors in ten seconds (section 7.12). |
| `denied`, `too_large`, `not_permitted` | `GNext.Package.Upload.Deny` | The server refuses an upload (section 7.14). |

## Appendix E. Registry of event types

| Event type | Sent by | Meaning |
|---|---|---|
| `notice` | any server | A line of text for the player (section 4.4). |
| `frame.opened`, `frame.closed`, `frame.resized` | client, as `GNext.Frame.*` | Frame events (section 6.9). These are messages, not `GNext.Event` types. |

Packages define their own event types in their own namespace. A client that does not
recognise an event type shows it as text (section 4.3).

## Appendix F. Registry of telnet capability bits

The client reports these in MTTS, the terminal type answer (section 3.2). The bits add
up to the value the client sends, as the MTTS standard describes.

| Bit | Name | Use in GMCP+ |
|---|---|---|
| 1 | ANSI | Colour tier `ansi16` (with no bit 8). |
| 2 | VT100 | Not used. |
| 4 | UTF-8 | Character encoding (section 3.2). |
| 8 | 256 colours | Colour tier `ansi256`. |
| 16 | Mouse tracking | Mouse input. |
| 32 | OSC colour palette | Not used. |
| 64 | Screen reader | The client is read aloud. |
| 128 | Proxy | The client is a proxy for several users. |
| 256 | Truecolor | Colour tier `truecolor`. Truecolor clients also support 256 colours. |
| 512 | MNES | Environment exchange. |
| 1024 | MSLP | Clickable links. |
| 2048 | SSL | Encryption on the connection. |

A client with no ANSI bit has colour tier `mono` (section 6.14).

## Appendix G. Limits

| Limit | Value | Where |
|---|---|---|
| Body size, default | 16 384 bytes | Section 2.2 |
| Body size, announced maximum | 4 096 to 1 048 576 bytes | Section 3.2 |
| Subscription update interval (`rate_ms`) | 100 to 60 000 ms | Section 4.1 |
| Epoch (`q`) | below 2^21 | Section 4.2.1 |
| Sequence within an epoch | 1 to 2^32 - 1 | Section 4.2.1 |
| Resyncs per package | one per second | Section 4.2 |
| Package archive | 4 MiB, or lower if the server says | Section 7.2 |
| Unpacked package total | 16 MiB, ratio at most 20 | Section 7.2 |
| Zstd window | 8 MiB | Section 7.2 |
| Files per package | 512 | Section 7.2 |
| One script module | 2 MiB | Section 7.2 |
| Running packages per connection | 8 | Section 7.2 |
| Inline package delivery | 128 KiB | Section 7.9 |
| Sound voices | at least 16 | Section 14.3 |
| Sound messages | a client MAY drop more than 20 a second | Section 14.3 |
| Typing repeat and idle | 10 seconds by default | Section 14.2 |
| Textport width, side layout | 60 to 120 columns, default 80 | Section 6.13 |
| Textport expanded | at least 80% of the height or width | Section 6.13 |
| Textport transition, graphical | 250 to 400 ms | Section 6.13 |
| Textport transition, terminal | 150 to 250 ms, four steps | Section 6.13 |
| Controls | `F3` (expand), `F4` (screen-off), rebindable | Section 6.13 |
| Transitions and states per layout | 64 | Section 6.17 |
| Transition duration, `ms` | 0 to 5000 | Section 6.17 |
| `steps(n)` | `n` from 1 to 100 | Section 6.17 |
| Callback time budget | 50 ms | Section 7.12 |
| Timer, minimum | 50 ms | Section 7.12 |
| Callback errors before disabling | three in ten seconds | Section 7.12 |
| Sound map entries | no fixed limit; each file within section 14.3 | Section 14.3 |

## Appendix H. Examples

The `examples/` folder in this repository holds reference files that follow the rules
above: a complete package (`examples/package/`), one JSON file per wire message
(`examples/messages/`), and a byte-level handshake and subscription (`examples/wire.md`).
They are examples, not conformance tests (open question O7).

## Appendix I. Glossary

- **Package.** A signed archive (`.gnpk`, or `.wpk`) with a `package.xml` manifest.
- **Layout.** A description of what a screen looks like: frames, widgets and bindings
  (section 6.2). A layout is content.
- **Place.** Where the player is: a ship, a console, a room. The game sets places, and
  routes turn them into views (sections 4.5 and 6.18).
- **View.** A named layout, widget set or panel list that a package offers, with its
  requirements (section 6.12).
- **Class.** How a client draws: `graphical`, `cell` or `text` (section 6.1).
- **Colour tier.** `mono`, `ansi16`, `ansi256` or `truecolor` (section 6.14).
- **Feature set.** A named part of cairn that a client declares, such as `layout` or
  `widgets` (section 6.11).
- **Entry point.** A script file in a package, in one language, with the libraries it
  needs (section 7.4).
- **Library.** A package that provides a standard library, such as cairn (section 7.10).
- **Host ABI.** A client's own interface for libraries. It is outside this specification
  (section 1.1).
- **Fallback.** What a widget or view becomes when a client cannot draw it (sections 6.5
  and 6.14).
- **Floor.** The view that needs no class and no colour tier, which every package offers
  with a richer view (section 6.14).
- **Textport.** The game's text pane. Always drawn (section 6.13).
- **Integrity counter, `q`.** The counter that packs epoch and sequence (section 4.2.1).
- **View.** A named unit that holds layout alternatives (section 7.3).
- **Audience.** Who may use a layout alternative: `all` or one named client (section 6.12).
- **Place kind.** The game's name for a kind of place. The specification defines none
  (section 4.5).
