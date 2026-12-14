import socket
import threading
HOST="127.0.0.1"
PORT=9999
client=socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

def receive_message():
    while True:
        try:
            message,server=client.recvfrom(1024)
            print("\n"+message.decode())
        except:
            break

thread=threading.Thread(
    target=receive_message,
    daemon=True
)
thread.start()
print("connected to udp chat server")
while  True:
    message=input("you :")
    if message.lower()=="exit":
        break

    client.sendto(
        message.encode(),
        (HOST,PORT)

    )
client.close()
