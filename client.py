import socket
import os

HOST = '127.0.0.1'
PORT = 65432
BUFFER_SIZE = 1024

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client.connect((HOST, PORT))
    print(f"Connected to server at {HOST}:{PORT}")

    while True:
        command = input("\nEnter command (LOGIN, MSG, FILE, QUIT): ")

        if command.upper().startswith("FILE"):
            filename = input("Enter file name: ")

            if not os.path.exists(filename):
                print("File does not exist.")
                continue

            filesize = os.path.getsize(filename)

            file_command = f"FILE {filename} {filesize}"
            client.sendall(file_command.encode())

            response = client.recv(BUFFER_SIZE).decode()
            print("Server:", response)

            if response.startswith("150"):
                with open(filename, "rb") as f:
                    while True:
                        data = f.read(BUFFER_SIZE)
                        if not data:
                            break
                        client.sendall(data)

                final_response = client.recv(BUFFER_SIZE).decode()
                print("Server:", final_response)

        else:
            client.sendall(command.encode())

            response = client.recv(BUFFER_SIZE).decode()
            print("Server:", response)

            if command.upper() == "QUIT":
                break

except Exception as e:
    print("Error:", e)

finally:
    client.close()
    print("Disconnected from server.")