import socket
HOST="127.0.0.1"
PORT=9999
server=socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

server.bind((HOST,PORT))
print("udp chat server started")
clients=set()

while True:
    message,address=server.recvfrom(1024)
    clients.add(address)
    print(f"{address}:{message.decode()}")
    response=f"client{address}:{message.decode()}"

    for client in clients:
        if client!=address:
            server.sendto(
                response.encode(),
                client
            )
