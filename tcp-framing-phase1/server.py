import socket
import struct

HOST = "127.0.0.1"
PORT = 9001

# Must match the client's 5-byte header:
#   Type (1 byte) + Length (4 bytes, unsigned, network byte order).
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
TEXT_MESSAGE_TYPE = 1
RECV_CHUNK_SIZE = 4096


def recv_exact(sock: socket.socket, size: int):
    """
    Read exactly `size` bytes from a TCP stream.

    Returns None only when the peer closes cleanly before any byte is read.
    If the peer closes halfway through a header or payload, raise
    ConnectionError because the frame is incomplete.
    """
    chunks = []
    bytes_received = 0

    while bytes_received < size:
        chunk = sock.recv(size - bytes_received)
        if chunk == b"":
            if bytes_received == 0:
                return None
            raise ConnectionError(
                f"Connection closed after {bytes_received} of {size} bytes"
            )

        chunks.append(chunk)
        bytes_received += len(chunk)

    return b"".join(chunks)


def receive_message(sock: socket.socket):
    """Read one complete framed message; return None on clean connection close."""
    header = recv_exact(sock, HEADER_SIZE)
    if header is None:
        return None

    message_type, payload_length = struct.unpack(HEADER_FORMAT, header)

    if message_type != TEXT_MESSAGE_TYPE:
        raise ValueError(f"Unsupported message type: {message_type}")

    payload = recv_exact(sock, payload_length)
    if payload is None:
        # A zero-length payload is valid; recv_exact(sock, 0) returns b"".
        payload = b""

    return payload.decode("utf-8")


def main() -> None:
    # The listening socket accepts a connection; `conn` carries its data.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()

        print(f"Listening on {HOST}:{PORT}")

        conn, addr = server_socket.accept()
        print(f"Connected by {addr}")

        with conn:
            while True:
                message = receive_message(conn)
                if message is None:
                    print("Client closed the connection.")
                    break

                print(message)


if __name__ == "__main__":
    main()
