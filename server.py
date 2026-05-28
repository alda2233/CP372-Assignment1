import socket
import os

# --- CONFIGURATION ---
HOST = '127.0.0.1'  # Localhost
PORT = 65432        # Arbitrary non-privileged port
BUFFER_SIZE = 1024
RECEIVED_DIR = 'received_files'

# Ensure the file transfer directory exists (Rishab's component)
if not os.path.exists(RECEIVED_DIR):
    os.makedirs(RECEIVED_DIR)


def handle_client(client_socket, client_address):
    """
    Handles the lifecycle of a single connected client.
    """
    print(f"[STATUS] Client connected from {client_address}")
    is_logged_in = False
    current_user = None

    try:
        while True:
            # Receive data from the client
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                # No data means the client disconnected abruptly or closed the socket
                break

            # Decode the incoming raw message
            request = data.decode('utf-8').strip()
            if not request:
                continue

            # Parse command and arguments (Protocol Design)
            parts = request.split(' ', 1)
            command = parts[0].upper()
            args = parts[1] if len(parts) > 1 else ""

            # --- COMMAND ROUTING ---
            
            # 1. QUIT Command
            if command == 'QUIT':
                print(f"[STATUS] Client {client_address} requested disconnection.")
                client_socket.sendall(b"200 BYE Graceful disconnection successful.")
                break

            # 2. LOGIN Command (Integration point for Mohamed)
            elif command == 'LOGIN':
                username = args.strip()
                if not username:
                    client_socket.sendall(b"400 ERROR Username cannot be empty.")
                    continue
                
                # TODO: Mohamed to connect this to users.txt validation
                # Simple placeholder logic for now:
                is_logged_in = True
                current_user = username
                print(f"[STATUS] User '{current_user}' logged in successfully.")
                client_socket.sendall(f"200 OK Welcome {current_user}".encode('utf-8'))

            # 3. MSG Command (Integration point for Mohamed)
            elif command == 'MSG':
                if not is_logged_in:
                    client_socket.sendall(b"401 ERROR Unauthorized. Please LOGIN first.")
                    continue
                
                message_content = args
                print(f"[MSG RECEIVED] {current_user}: {message_content}")
                client_socket.sendall(b"200 OK Message received.")

            # 4. FILE Command (Integration point for Rishab)
            elif command == 'FILE':
                if not is_logged_in:
                    client_socket.sendall(b"401 ERROR Unauthorized. Please LOGIN first.")
                    continue

                try:
                    # Expecting payload syntax: "filename filesize"
                    meta_parts = args.split(' ')
                    if len(meta_parts) < 2:
                        client_socket.sendall(b"400 ERROR Invalid FILE syntax. Use: FILE filename filesize")
                        continue

                    filename = meta_parts[0]
                    filesize = int(meta_parts[1])

                    # Clear the path to prevent directory traversal vulnerabilities
                    safe_filename = os.path.basename(filename)
                    filepath = os.path.join(RECEIVED_DIR, safe_filename)

                    # Acknowledge that server is ready to receive raw binary payload
                    client_socket.sendall(b"150 READY Send file payload.")

                    # Receive the binary stream
                    bytes_received = 0
                    print(f"[STATUS] Receiving file '{safe_filename}' ({filesize} bytes)...")
                    
                    with open(filepath, 'wb') as f:
                        while bytes_received < filesize:
                            # Read what's remaining or max buffer size
                            remaining = filesize - bytes_received
                            chunk_size = min(BUFFER_SIZE, remaining)
                            file_data = client_socket.recv(chunk_size)
                            
                            if not file_data:
                                raise ConnectionError("Client disconnected during file stream.")
                            
                            f.write(file_data)
                            bytes_received += len(file_data)

                    print(f"[FILE RECEIVED] Successfully saved '{safe_filename}' to {RECEIVED_DIR}/")
                    client_socket.sendall(b"200 OK File transferred successfully.")

                except ValueError:
                    client_socket.sendall(b"400 ERROR File size must be an integer.")
                except Exception as e:
                    print(f"[ERROR] Error handling file transfer: {e}")
                    client_socket.sendall(f"500 ERROR File transfer failed: {e}".encode('utf-8'))

            # 5. Invalid Commands
            else:
                print(f"[ERROR] Unknown protocol command received: {command}")
                client_socket.sendall(b"400 ERROR Unknown command.")

    except ConnectionResetError:
        print(f"[ERROR] Connection reset unexpectedly by client {client_address}.")
    except Exception as e:
        print(f"[ERROR] An unexpected system exception occurred: {e}")
    finally:
        # Resource cleanup for this client session
        client_socket.close()
        print(f"[STATUS] Client disconnected from {client_address}")


def start_server():
    """
    Initializes the master server socket and waits continuously for incoming traffic.
    """
    # Create an IPv4 TCP Socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Allow quick re-binding to the port if restarting the server rapidly during testing
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        # Bind socket to the specified interface and port address
        server_socket.bind((HOST, PORT))
        # Listen for connections (backlog queue size of 1 since multithreading is disabled)
        server_socket.listen(1)
        print(f"[SERVER STARTED] Listening for a client connection on {HOST}:{PORT}...")

        # Main Server Loop: Must remain active until manually terminated (Ctrl+C)
        while True:
            try:
                # Program blocks here waiting for a new client connection handshake
                client_socket, client_address = server_socket.accept()
                
                # Single-threaded processing: executes until the client closes the loop
                handle_client(client_socket, client_address)
                
                print("[STATUS] Server returning to listening state for next incoming client...")
            except KeyboardInterrupt:
                # Allows clean manual termination via terminal
                print("\n[SERVER SHUTTING DOWN] Closing master sockets.")
                break
            except Exception as e:
                print(f"[ERROR] Error accepting new connections: {e}")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_server()