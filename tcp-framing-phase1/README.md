# TCP Stream Framing — Phase 1

## Problem

TCP provides a reliable, ordered **byte stream**, not a stream of application
messages. It does not preserve the boundaries between separate `sendall()`
calls. Therefore, one `recv()` may return bytes from multiple messages
(sticky/coalesced data), or only part of one message (fragmentation).

Calling `recv(1024)` means “read up to 1024 bytes,” not “read one complete
message.” A single call can also return fewer bytes than requested.

## Protocol and solution

Each message is sent using a fixed 5-byte header followed by its payload:

| Field | Size | Meaning |
|---|---:|---|
| Type | 1 byte | `1` means a UTF-8 text message |
| Length | 4 bytes | Unsigned payload length in bytes, in network byte order |
| Payload | Length bytes | UTF-8 encoded message |

Both programs use the `struct` format `!BI`:

- `!` selects network byte order (big-endian) and standard sizes without
  native padding.
- `B` is an unsigned 1-byte integer.
- `I` is an unsigned 4-byte integer.

`struct.calcsize("!BI")` is 5. The length is calculated from the encoded
payload (`len(payload)`), not from the number of characters in the Python
string. This matters for Persian and other non-ASCII text.

The server uses a loop in `recv_exact()` to collect all requested bytes,
because any individual `recv()` may return fewer bytes than requested. It
reads the complete header first, unpacks the type and length, and then reads
exactly that many payload bytes. It repeats this process until the client
closes the connection.

## Files

- `client.py` — connects to the server and sends two framed text messages.
- `server.py` — accepts one client and prints each complete message on its
  own line.

## How to run

Use Python 3. Run these commands in two separate terminals, from this folder.

Terminal 1:

```bash
python server.py
```

Terminal 2:

```bash
python client.py
```

Type a message when prompted. For example, typing `hello` makes the server
print:

```text
hello1
hello2
```

The server then detects that the client closed the connection and exits.

## Tests to perform

1. **Two messages:** enter `hello`; verify that the server prints `hello1`
   and `hello2` on separate lines.
2. **Busy server:** temporarily add `import time; time.sleep(1)` immediately
   before the server starts reading from `conn`. The two messages must still
   appear separately.
3. **Long message:** enter 3,000 characters; verify that the complete
   messages arrive.
4. **Persian text:** enter a Persian word; verify that it is displayed
   correctly.
5. **Closing:** after the client exits, verify that the server exits without
   an error.

The server handles one client connection, as required for Phase 1. It does
not implement concurrency, encryption, or additional message types.
