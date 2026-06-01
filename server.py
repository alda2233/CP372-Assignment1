import socket
import os

# --- CONFIGURATION ---
HOST = '127.0.0.1'
PORT = 65432
BUFFER_SIZE = 1024
RECEIVED_DIR = 'received_files'
USERS_FILE = 'users.txt'

# Ensure received_files folder exists
if not os.path.exists(RECEIVED_DIR):
    os.makedirs(RECEIVED_DIR)


def load_valid_users():
    """
    Reads valid usernames from users.txt
    """
    try:
        with open(USERS_FILE, 'r') as file:
            return [line.strip() for line in file if line.strip()]
    except FileNotFoundError:
        print("[ERROR] users.txt not found.")
        return []


def handle_client(client_socket, client_address):

    print(f"[STATUS] Client connected from {client_address}")

    is_logged_in = False
    current_user = None

    valid_users = load_valid_users()

    try:

        while True:

            data = client_socket.recv(BUFFER_SIZE)

            if not data:
                break

            request = data.decode('utf-8').strip()

            if not request:
                client_socket.sendall(
                    b"400 ERROR Empty command received."
                )
                continue

            parts = request.split(' ', 1)

            command = parts[0].upper()
            args = parts[1] if len(parts) > 1 else ""

            # =========================
            # QUIT
            # =========================
            if command == "QUIT":

                print(
                    f"[STATUS] Client {client_address} requested disconnection."
                )

                client_socket.sendall(
                    b"200 BYE Graceful disconnection successful."
                )

                break

            # =========================
            # LOGIN
            # =========================
            elif command == "LOGIN":

                username = args.strip()

                if not username:
                    client_socket.sendall(
                        b"400 ERROR Username cannot be empty."
                    )
                    continue

                if username not in valid_users:

                    print(
                        f"[ERROR] Invalid login attempt: {username}"
                    )

                    client_socket.sendall(
                        b"403 ERROR Invalid username."
                    )

                    continue

                is_logged_in = True
                current_user = username

                print(
                    f"[STATUS] User '{current_user}' logged in successfully."
                )

                client_socket.sendall(
                    f"200 OK Welcome {current_user}".encode('utf-8')
                )

            # =========================
            # MSG
            # =========================
            elif command == "MSG":

                if not is_logged_in:

                    client_socket.sendall(
                        b"401 ERROR Please LOGIN first."
                    )

                    continue

                message_content = args.strip()

                if not message_content:

                    client_socket.sendall(
                        b"400 ERROR Message cannot be empty."
                    )

                    continue

                print(
                    f"[MSG RECEIVED] {current_user}: {message_content}"
                )

                client_socket.sendall(
                    b"200 OK Message received."
                )

            # =========================
            # FILE
            # =========================
            elif command == "FILE":

                if not is_logged_in:

                    client_socket.sendall(
                        b"401 ERROR Please LOGIN first."
                    )

                    continue

                try:

                    meta_parts = args.split(' ')

                    if len(meta_parts) < 2:

                        client_socket.sendall(
                            b"400 ERROR Invalid FILE syntax. Use: FILE filename filesize"
                        )

                        continue

                    filename = meta_parts[0]
                    filesize = int(meta_parts[1])

                    safe_filename = os.path.basename(filename)

                    filepath = os.path.join(
                        RECEIVED_DIR,
                        safe_filename
                    )

                    client_socket.sendall(
                        b"150 READY Send file payload."
                    )

                    bytes_received = 0

                    print(
                        f"[STATUS] Receiving file '{safe_filename}' ({filesize} bytes)..."
                    )

                    with open(filepath, 'wb') as f:

                        while bytes_received < filesize:

                            remaining = filesize - bytes_received

                            chunk_size = min(
                                BUFFER_SIZE,
                                remaining
                            )

                            file_data = client_socket.recv(
                                chunk_size
                            )

                            if not file_data:
                                raise ConnectionError(
                                    "Client disconnected during file transfer."
                                )

                            f.write(file_data)

                            bytes_received += len(
                                file_data
                            )

                    print(
                        f"[FILE RECEIVED] Successfully saved '{safe_filename}'."
                    )

                    client_socket.sendall(
                        b"200 OK File transferred successfully."
                    )

                except ValueError:

                    client_socket.sendall(
                        b"400 ERROR File size must be an integer."
                    )

                except Exception as e:

                    print(
                        f"[ERROR] File transfer failed: {e}"
                    )

                    client_socket.sendall(
                        f"500 ERROR {e}".encode('utf-8')
                    )

            # =========================
            # INVALID COMMAND
            # =========================
            else:

                print(
                    f"[ERROR] Unknown command: {command}"
                )

                client_socket.sendall(
                    b"400 ERROR Unknown command."
                )

    except ConnectionResetError:

        print(
            f"[ERROR] Connection reset unexpectedly by client {client_address}"
        )

    except Exception as e:

        print(
            f"[ERROR] Unexpected server exception: {e}"
        )

    finally:

        client_socket.close()

        print(
            f"[STATUS] Client disconnected from {client_address}"
        )


def start_server():

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    try:

        server_socket.bind((HOST, PORT))

        server_socket.listen(1)

        print(
            f"[SERVER STARTED] Listening on {HOST}:{PORT}"
        )

        while True:

            try:

                client_socket, client_address = (
                    server_socket.accept()
                )

                handle_client(
                    client_socket,
                    client_address
                )

                print(
                    "[STATUS] Waiting for next client..."
                )

            except KeyboardInterrupt:

                print(
                    "\n[SERVER SHUTTING DOWN]"
                )

                break

            except Exception as e:

                print(
                    f"[ERROR] Accept failed: {e}"
                )

    finally:

        server_socket.close()


if __name__ == "__main__":
    start_server()