import socket
import struct

HOST = "127.0.0.1"
PORT = 9001

# Header layout (exactly 5 bytes):
#   Type:   1 byte  (B = unsigned byte; 1 means UTF-8 text)
#   Length: 4 bytes (I = unsigned 32-bit integer)
#   ! means network byte order (big-endian), with no native padding.
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
TEXT_MESSAGE_TYPE = 1


def send_message(sock: socket.socket, message: str) -> None:
    """Encode and send one framed UTF-8 text message."""
    payload = message.encode("utf-8")
    header = struct.pack(HEADER_FORMAT, TEXT_MESSAGE_TYPE, len(payload))

    # TCP is a byte stream, so send the header and payload in order.
    sock.sendall(header)
    sock.sendall(payload)


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((HOST, PORT))

        message = input("Enter a message to send: ")

        # Keep the two-message behavior of the original client.
        send_message(client_socket, message + "1")
        send_message(client_socket, message + "2")


if __name__ == "__main__":
    main()
