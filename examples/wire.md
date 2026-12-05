# Wire example: handshake and one subscription

Telnet option 201 (GMCP) is `0xC9`. A GMCP frame is `IAC SB 201 <body> IAC SE`, with
`IAC` = `ff`, `SB` = `fa`, `SE` = `f0`. The body is a package name, a space, and JSON.

## Negotiation

```
server -> ff fb c9                       IAC WILL 201
client -> ff fd c9                       IAC DO 201        (GMCP is on)
```

## Handshake

```
client -> ff fa c9 "Core.Hello {"client":"ExampleClient","version":"0.1.0"}" ff f0
client -> ff fa c9 "Core.Supports.Set ["GNext.Core 1","GNext.Subscribe 1","GNext.Layout 1","GNext.Integrity 1"]" ff f0
server -> ff fa c9 "GNext.Core.Welcome {"edition":"1","features":{"GNext.Subscribe":1,"GNext.Integrity":1},"limits":{"max_body":16384,"max_subs":16}}" ff f0
client -> ff fa c9 "GNext.Core.Client {"classes":["cell"],"widgets":["radar"]}" ff f0
```

Integrity is announced and accepted, so data carries `q`.

## One subscription

```
client -> ff fa c9 "GNext.Subscribe {"subs":[{"pkg":"Char.Vitals","rate_ms":1000}]}" ff f0
server -> ff fa c9 "GNext.Subscribed {"subs":[{"pkg":"Char.Vitals","rate_ms":1000,"source":"client","ok":true}]}" ff f0
server -> ff fa c9 "Char.Vitals {"q":4294967297,"f":{"hp":40,"maxhp":60}}" ff f0
server -> ff fa c9 "Char.Vitals {"q":4294967298,"p":{"hp":38}}" ff f0
```

The first data message is a snapshot (`f`) at `q` = epoch 1, seq 1. The second is a
patch (`p`) at seq 2. If the client missed seq 2, it would send
`GNext.Resync {"pkg":"Char.Vitals","have":4294967297}`.

Any `ff` byte inside a body is sent as `ff ff`. These examples contain none.
