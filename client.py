#client.py
import socket
import threading

nickname = input("choose a nickname: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('127.0.0.1', 55555))

def receive():
    while True:
        try:
            message = client.recv(1024).decode('ascii')
            if message == 'NICK':
                client.send(nickname.encode('ascii'))
            elif 'You are the admin!' in message:
                print(f"\n*** {message} ***")
                print("Admin commands: /kick <nickname>")
            elif 'kicked' in message.lower():
                print(f"\n*** {message} ***")
                if 'You have been kicked' in message:
                    client.close()
                    break
            else:
                print(message)
        except:
            print("An error occurred!")
            client.close()
            break

def write():
    while True:
        message_input = input("")
        if message_input.startswith('/kick '):
            # Send kick command directly
            client.send(message_input.encode('ascii'))
        else:
            # Send regular message with nickname
            message = f'{nickname}: {message_input}'
            client.send(message.encode('ascii'))

receive_thread = threading.Thread(target=receive)
receive_thread.start()

write_thread = threading.Thread(target=write)
write_thread.start()