# GMCP+ 1.0: the protocol

This document defines the wire: the telnet option, the handshake, data and subscriptions,
places, commands, the messages a package uses, and the protocol's registries. The package
format is in SPEC.PACKAGE.md. Its sections are numbered II, and a reference to another document carries that document's prefix (SPEC.md is I, SPEC.PACKAGE.md is III).

---

## II.2 The wire layer (GMCP, as GMCP+ reads it)

### II.2.1 Negotiation

GMCP runs as Telnet option 201 (`0xC9`), negotiated like any other option.

```
Server -> IAC WILL 201       ff fb c9    "I can send GMCP."
Client -> IAC DO   201       ff fd c9    "Send it."
```

- GMCP is on when the server has seen `IAC DO 201` after its `IAC WILL 201`,
  and has not since seen `IAC DONT 201` or `IAC WONT 201`.
- A client that implements GMCP MUST answer `IAC DO 201` to `IAC WILL 201`.
- A client SHOULD send `Core.Hello` and `Core.Supports.Set` as its first
  messages after the option is on (section II.2.3).

Reference: the GMCP standard as documented on [mudstandards.org](https://mudstandards.org/category/gmcp)
and the [Gammon Forum copy](https://www.gammon.com.au/gmcp). GMCP+ takes its
framing and `Core` rules from there and does not restate them in full.

### II.2.2 Framing

```
IAC SB 201 <body> IAC SE
body = package-name [ SP json-text ]
```

1. **Package names** are ASCII and match `^[A-Z][a-z0-9]*(\.[A-Z][a-z0-9]*)*$`,
   at most 64 bytes. Each segment is one capital letter followed by lowercase
   letters or digits. Underscores and capitals inside a segment are not allowed.
   The rule is taken from the CMCP 0.2 precursor (section I.13), and it keeps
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
6. **Size.** Each side announces the largest body it accepts (section II.4.2). The
   default when none is announced is 16 384 bytes. A receiver that gets a larger
   body MUST discard it, continue reading to `IAC SE`, and keep the connection.

### II.2.3 The Core package

GMCP+ uses `Core` exactly as the GMCP standard defines it:

| Message | Direction | Meaning |
|---|---|---|
| `Core.Hello {client, version}` | client to server | Identifies the client. MUST be the client's first GMCP message. Both fields are required. |
| `Core.Supports.Set [ "Name version", ... ]` | client to server | Replaces the client's list of supported packages. |
| `Core.Supports.Add` / `Core.Supports.Remove` | client to server | Adds or removes entries. |
| `Core.Ping` / `Core.Ping <rtt>` | both | Round-trip timing. |
| `Core.KeepAlive` | client to server | Resets the server's idle timer. |
| `Core.Goodbye "text"` | server to client | Sent before the server disconnects. |

The keys in `Core.Hello` are JSON keys and are case-sensitive. See section II.2.4.

### II.2.4 Names and case

- **Package and message names use TitleCase:** each dot-separated segment starts
  with an uppercase letter and continues with lowercase letters or digits (for
  example `Core.Hello`, `Char.Vitals`, `GNext.Subscribe`). This is the form
  mudstandards uses for its packages (see [Core](https://mudstandards.org/gmcp/core)
  and [Char](https://mudstandards.org/gmcp/char)). Section II.2.2 gives the exact
  pattern.
- **Senders MUST send `GNext.*` names in TitleCase.** Receivers match all package
  names case-insensitively, so a client that receives a lowercase or mixed-case
  name from another package does not fail.
- Some mudstandards proposals use lowercase segments (for example `mudstd.room`).
  This specification does not adopt them as GMCP+ names. They are recognised only
  if they are adopted under their own specification (section II.2.5).
- **Name matching** is case-insensitive. The Achaea GMCP specification says so for
  module and message names. The GMCP+ reading is the same.
- **JSON keys are case-sensitive. *Open (O1):*** mudstandards mixes forms: the
  Core page example uses `"Client"` and `"Version"`, and its schema uses
  `"client"` and `"version"`. This specification proposes lowercase keys, because
  the schema is the formal definition. The owner must confirm this.

### II.2.5 Other packages

Game packages such as `Char.Vitals` or `Room.Info` are defined by their own
specifications. GMCP+ does not redefine them. A GMCP+ client treats them as
ordinary GMCP packages. A server MAY send them to any GMCP client.

GMCP+ recognises the following packages in common use. Recognising a package
means a client does not treat it as unknown, and a client MAY use it. It does
not mean the package is part of GMCP+.

| Package | Specified by | Used for | Status in GMCP+ |
|---|---|---|---|
| `Core.*` | mudstandards (Core) | Handshake, keep-alive, ping | Required (section II.2.3) |
| `Char.Base`, `Char.Name`, `Char.StatusVars` | mudstandards (Char) | Identity and static character data | Recognised |
| `Char.Vitals` | mudstandards (Char) | Health and other live values | Recognised; a `bar` or `gauge` binding source |
| `Char.Skills`, `Char.Items` | IRE and mudstandards | Skills and inventory | Recognised |
| `Room.Info`, `Room.Players`, `Room.AddPlayer`, `Room.RemovePlayer`, `Room.WrongDir` | mudstandards (Room) | Current room and its occupants | Recognised |
| `Comm.Channel` | Aardwolf, via mudstandards | Chat channels | Recognised |
| `Group` | Aardwolf, via mudstandards | Group members | Recognised |
| `Config` | Aardwolf, via mudstandards | Reading and changing game options | Recognised |
| `Client.Media` | Mudlet, via mudstandards | Sound, music and video | Kept as Mudlet's file-playback model (section II.9.2) |
| `Client.GUI` | Mudlet, via mudstandards | Automatic UI package offer after login | Open (section II.9.2) |
| `Client.Typing` | SharpMUSH, via mudstandards | Typing indicators for the room and other scopes | **Embedded** (section II.14.2) |
| `Char.Login` | Mudlet, via mudstandards (draft) | Sending credentials and login methods | **Embedded** with security rules (section II.14.1) |
| `Mudstd.Frame.*` | mudstandards (proposal) | Frames: windows, docks, tabs, terminal and image content | **Adopted** as `GNext.Frame.*` (section III.6.9) |
| `Mudstd.Resources.*` | mudstandards (proposal) | Gauges for stats (health, mana) | Candidate, overlaps with layout bindings (O8) |
| `Mudstd.Dialog.*` | mudstandards (proposal) | Talking to NPCs; dialogue choices | Candidate (O8) |
| `Loci.Menu`, `Loci.Hotkey` | LociTerm, via mudstandards | Server-defined menus and hotkeys | Candidate, overlaps with command catalogue (O8) |
| `MSDP` over GMCP | Mudhalla, via mudstandards | MSDP variables inside GMCP | Recognised, not defined |

Mudstandards marks many of these as proposals. A proposal is recognised but not
adopted until its own specification is final.

---

## II.3 Negotiating GNext

### II.3.1 Announcing support

A GNext client announces GNext features with `Core.Supports`, as it would any
package. The entries are `Name version` strings:

```
Core.Supports.Set [ "GNext.Core 1", "GNext.Cmd 1", "GNext.Subscribe 1",
                    "GNext.Layout 1", "GNext.Package 1" ]
```

Integrity (`GNext.Integrity 1`, section II.4.2.1) is optional and negotiated the same
way. A feature is active only when both sides advertise it. A server that does not
see `GNext.Core` in the list MUST NOT send any `GNext.*` message except those
the client has asked for.

### II.3.2 The handshake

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
| `commands` | Optional. The command catalogue (section II.5.2). |
| `packages` | Optional. Packages the client may offer to install (section III.7.9). |
| `assets` | Optional. `{origin, base}`: where the server's packages are fetched (section III.7.9). |

**`GNext.Core.Client`** (client to server) carries the client's presentation
capabilities:

| Field | Meaning |
|---|---|
| `classes` | Array of presentation classes the client can draw: `graphical`, `cell`, `text` (section III.6.1). |
| `widgets` | Optional. Names of the optional widgets the client implements (section III.6.4). Core widgets are never listed. |
| `max_body` | Optional. The largest body the client accepts, if it differs from the default. |

Colour depth and character encoding are not sent here. They come from telnet:
the server reads them from the TTYPE cycle (MTTS bit field, ANSI, UTF-8, 256
colours, truecolor) and from the CHARSET option. Telnet reports what the client
claims to render. `GNext.Core.Client` reports what it can draw, which telnet cannot.

A server MUST choose layout variants (section III.6.3) using `GNext.Core.Client` and
the telnet colour and encoding answers. A client that sends no `GNext.Core.Client`
is treated as `classes: ["text"]`.

### II.3.3 Changing features

A client changes its features with `Core.Supports.Add` or `Core.Supports.Remove`.
The server MUST send a new `GNext.Core.Welcome` after any change to a `GNext.*`
entry. The new Welcome replaces the previous one. Subscriptions and places that
depend on a removed feature MUST be ended by the server, and the server SHOULD say
so in a `GNext.Event` (section II.4.4).

---

## II.4 Live data and subscriptions (`GNext.Subscribe`)

### II.4.1 Subscriptions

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
   client needs, including its current place (section II.4.5) and the packages it should
   subscribe to.

The client never assumes that a subscription survived: after any connect it reads the
`GNext.Subscribed` reply, not its own memory.

`rate_ms` is the minimum interval between updates, from 100 to 60 000. A server
MAY apply a higher floor and MUST report the interval it granted in
`GNext.Subscribed`. `args` are package-defined. Unknown args are ignored.

A server MUST answer a subscription with a full snapshot (section II.4.2), then send
updates. A server MUST NOT send data for a package the client has not subscribed
to.

### II.4.2 Data messages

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

**Plain client rules.** A client that has not negotiated integrity (section II.4.2.1)
relies on TCP for order and delivery.

| Message | Condition | Action |
|---|---|---|
| `f` | any | Replace the document. |
| `p` | a document is held | Apply the patch. |
| `p` | no document is held | Drop it, and request a snapshot (section II.4.2.1, resync). |

**Resync.** `GNext.Resync {"pkg": "Char.Vitals"}` (client to server) asks for a
snapshot. A client SHOULD send at most one resync per package per second. A server
MUST answer a resync for a subscribed package with a snapshot.

### II.4.2.1 Integrity (optional feature GNext.Integrity)

Integrity adds a counter to every data message, so a receiver can detect a gap,
a duplicate or stale data, and so that a relay that drops or reorders messages can be
detected. It is an optional feature, and it is negotiated.

**Negotiation.** A client that implements integrity announces `GNext.Integrity 1`
with `Core.Supports`. The server MUST send the counter only on connections where the
client has announced it. A client that has announced it MUST accept the counter.
A client that has not announced it receives the plain form of section II.4.2.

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

### II.4.3 Events

`GNext.Event {type, level?, text?, data?, t?}` (server to client) reports one-off
happenings. Events carry no `seq`. Event types are defined by the package that
emits them. Clients SHOULD show unknown event types as text.

### II.4.4 Event examples and notices

A server uses `GNext.Event` with `type: "notice"` to tell the player something the
client should show as a line of text. Clients MUST show notices even if they do
not draw a layout.

### II.4.5 Places (`Player.Place`)

The client needs to know where the player is, so it can choose the views to show. That
is state, not a happening, so it is a data package, `Player.Place`, and not a message
stream. It is subscribed like any package (section II.4.1), its snapshot comes on subscribe,
and each change is a patch (section II.4.2).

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
| `kind` | The game's name for the kind of place. The specification defines no kinds. A game uses its own names, and routes (section III.6.18) match on them. |
| `id` | The identifier of the place, unique within its kind. |
| `label` | Optional. The name the player sees. |
| `ship` | Optional. The `id` of the ship the place is on. |
| `theme` | Optional. A suggested look (section III.6.19). The client may ignore it. |

**Rules (normative).**

1. **Order.** `places` is replaced as a whole on each change, because an array is replaced
   whole in a merge patch (section II.4.2). The sequence number of section II.4.2 orders the
   changes, so no separate counter is needed.
2. **Only the game changes it.** The server sets places when the player moves, mans a
   console, boards or leaves a ship, or is moved by an admin or a script. The client
   never sends a place.
3. **Empty is valid.** An empty `places` list means the player is in no place with a
   screen. The client shows only the textport.
4. **Text is never replaced.** A place changes the screens, never the textport
   (section III.6.13).
5. **Closing is local.** Hiding a screen (screen-off, section III.6.13) sends nothing. The
   game decides when a place ends, by changing `places`.
6. **Requirements.** A client subscribes to `Player.Place` only if it advertised
   `GNext.Layout` (section II.3.1).
7. **Remembered choice.** The client remembers the player's presentation choice for each
   place, keyed by game origin, `kind` and `id`, and offers it again when the place
   returns. A new place uses the `layout_mode` default (section III.6.14).


---

## II.5 Commands (`GNext.Cmd`)

### II.5.1 Messages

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

### II.5.2 The catalogue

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

### II.5.3 Error codes

| Code | Meaning |
|---|---|
| `unknown_cmd` | No such verb. |
| `bad_args` | Arguments do not match the catalogue. |
| `not_available` | The verb is not available in the current context. |
| `stale_epoch` | The epoch does not match. |
| `rate_limited` | Too many commands. |
| `denied` | Refused by the game. |

---

## II.9 Compatibility

### II.9.1 GMCP-only clients

A client that does not advertise `GNext.Core` sees only GMCP. A server MUST NOT
send any `GNext.*` message to a client that did not advertise it.

### II.9.2 Packages from other lineages

A client MAY accept the Mudlet `Client.*` packages below as aliases. Each alias keeps
the meaning Mudlet gives it, and each is described here so an implementer does not need
Mudlet's own documentation.

**`Client.GUI`.** The server sends `Client.GUI {"version": 1, "url": "https://..."}`
after login. The client treats it as an offer to install a package:

1. The client fetches the URL under the rules of section III.7.9 (`https`, and the game's
   origin unless the player allows another host).
2. If the archive is a `.gnpk` or `.wpk` package, it follows section III.7: verification,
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

`Client.Media` is separate from `GNext.Sound` (section II.14.3). It is not subject to the
category and event rules, but a client SHOULD route it through the master volume and
mute, as section II.14.3 says.

Each alias is documented here with its source before it is implemented.

### II.9.3 Unknown packages

A client MUST ignore a package it does not know, as GMCP requires. It MUST NOT
disconnect or report an error to the player for an unknown package.

---

## II.14 Embedded packages

GMCP+ embeds the packages below. Each is defined here, not by reference, so a
client that implements GMCP+ implements them as written. Names are TitleCase, as
in section II.2.4. Each one also accepts its mudstandards name as an alias.

### II.14.1 Char.Login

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

### II.14.2 Client.Typing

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

### II.14.3 GNext.Sound

`GNext.Sound` is GMCP+'s semantic sound model. The server names an event; the
client decides what the event sounds like, from a sound map and the player's own
choices. The server never names a file. For the file-playback model that Mudlet
and MSP use, see `Client.Media` (section II.9.2). The two are separate and both may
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

**Sound maps and packs.** A sound pack is a signed package (section III.7) that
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

**Client.Media compatibility.** A client that plays `Client.Media` SHOULD route
that playback through the same master volume and mute. `Client.Media` is not
subject to the category and event rules above.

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
| `missing_function` | `GNext.Support.Report` | A layout names a function the entry does not export (section III.7.12). |
| `unknown_easing` | `GNext.Support.Report` | An easing outside the version-1 vocabulary (section III.6.17). |
| `unsupported_property` | `GNext.Support.Report` | A transition names a property that is not animatable (section III.6.17). |
| `transition_cycle` | `GNext.Support.Report` | `after` references form a cycle (section III.6.17). |
| `limit_exceeded` | `GNext.Support.Report` | A layout or callback is over a declared limit (sections III.6.17 and III.7.12). |
| `unsupported_animation` | `GNext.Support.Report` | The client does not claim the `animation` feature set (section III.6.17). |
| `missing_theme` | `GNext.Support.Report` | A suggested or chosen look is not installed; the default is used (section III.6.19). |
| `script_error` | `GNext.Support.Report` | A callback raised an error; it is logged and counted (section III.7.12). |
| `callback_disabled` | `GNext.Support.Report` | A callback was disabled after three errors in ten seconds (section III.7.12). |
| `denied`, `too_large`, `not_permitted` | `GNext.Package.Upload.Deny` | The server refuses an upload (section III.7.14). |

## Appendix E. Registry of event types

| Event type | Sent by | Meaning |
|---|---|---|
| `notice` | any server | A line of text for the player (section II.4.4). |
| `frame.opened`, `frame.closed`, `frame.resized` | client, as `GNext.Frame.*` | Frame events (section III.6.9). These are messages, not `GNext.Event` types. |

Packages define their own event types in their own namespace. A client that does not
recognise an event type shows it as text (section II.4.3).

## Appendix F. Registry of telnet capability bits

The client reports these in MTTS, the terminal type answer (section II.3.2). The bits add
up to the value the client sends, as the MTTS standard describes.

| Bit | Name | Use in GMCP+ |
|---|---|---|
| 1 | ANSI | Colour tier `ansi16` (with no bit 8). |
| 2 | VT100 | Not used. |
| 4 | UTF-8 | Character encoding (section II.3.2). |
| 8 | 256 colours | Colour tier `ansi256`. |
| 16 | Mouse tracking | Mouse input. |
| 32 | OSC colour palette | Not used. |
| 64 | Screen reader | The client is read aloud. |
| 128 | Proxy | The client is a proxy for several users. |
| 256 | Truecolor | Colour tier `truecolor`. Truecolor clients also support 256 colours. |
| 512 | MNES | Environment exchange. |
| 1024 | MSLP | Clickable links. |
| 2048 | SSL | Encryption on the connection. |

A client with no ANSI bit has colour tier `mono` (section III.6.14).
