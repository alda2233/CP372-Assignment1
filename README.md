# CP372-Assignment1



A simple TCP client-server application written in Python using sockets. The
client connects to the server, logs in, and can send messages and transfer
files. The server handles one client at a time and keeps running after a
client disconnects.

## Required Dependencies

- Python 3 (tested on Python 3.14)
- No external libraries or installations needed — the app uses only Python's
  built-in `socket` and `os` modules, which come with Python.

## How to Run

You need two terminals: one for the server, one for the client.

**1. Start the server** (in the first terminal):

```bash
python3 server.py
```

The server will start listening on `127.0.0.1:65432`.

**2. Start the client** (in a second terminal):

```bash
python3 client.py
```

The client connects to the server and prompts you to enter commands.

## Commands

| Command | What it does |
|---|---|------------------------
| `LOGIN <username>` | Log in using a username listed in `users.txt`. Required before MSG or FILE. |
| `MSG <message>` | Send a text message to the server. |
| `FILE` | Send a file. The client then asks for the filename; the file is transferred and saved on the server. |
| `QUIT` | Disconnect from the server. |

Example:

```
LOGIN Rishab
MSG Hello server
FILE
(enter filename when prompted)
QUIT
```

## Folder Structure

```
CP372-Assignment1/
├── server.py          # Server program
├── client.py          # Client program
├── users.txt          # List of valid usernames (one per line)
├── README.md          # This file
├── protocol.pdf       # Protocol and command syntax documentation
└── received_files/    # Files sent via FILE are saved here (created automatically)
```

## Notes

- You must `LOGIN` with a valid username before using `MSG` or `FILE`.
- Files received from the client are saved into the `received_files/` folder,
  which the server creates automatically if it doesn't exist.

## Testing

The application was tested for the following cases:

- Server starts and accepts a client connection
- Valid login succeeds; invalid username is rejected
- Messages are received and acknowledged by the server
- Files are transferred from client to server and saved correctly
- Sending a non-existent file produces an error message
- Client disconnects cleanly and the server keeps running for the next client