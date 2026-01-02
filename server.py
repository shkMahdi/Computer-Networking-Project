#server.py
import threading
import socket

host = '127.0.0.1'
port = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((host, port))
server.listen()

clients = []
nicknames = []
admin = None  # First user becomes admin

def broadcast(message):
    for client in clients:
        client.send(message)
        

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            
            # Check if it's a kick command from admin
            if message.decode('ascii').startswith('/kick ') and is_admin(client):
                target_nickname = message.decode('ascii')[6:].strip()
                kick_user(target_nickname, get_nickname(client))
            else:
                broadcast(message)
        except:
            remove_client(client)
            break

def is_admin(client):
    """Check if client is admin"""
    try:
        index = clients.index(client)
        return nicknames[index] == admin
    except:
        return False

def get_nickname(client):
    """Get nickname of a client"""
    try:
        index = clients.index(client)
        return nicknames[index]
    except:
        return None

def kick_user(target_nickname, admin_nickname):
    """Kick a user from the chat"""
    if target_nickname in nicknames:
        index = nicknames.index(target_nickname)
        target_client = clients[index]
        
        # Send kick message to target
        target_client.send(f'You have been kicked by admin {admin_nickname}!'.encode('ascii'))
        
        # Broadcast kick message
        broadcast(f'{target_nickname} was kicked by {admin_nickname}!'.encode('ascii'))
        
        # Remove the client
        remove_client(target_client)
    else:
        # Find admin client and send error
        if admin_nickname in nicknames:
            admin_index = nicknames.index(admin_nickname)
            admin_client = clients[admin_index]
            admin_client.send(f'User {target_nickname} not found!'.encode('ascii'))

def remove_client(client):
    """Remove client from server"""
    if client in clients:
        index = clients.index(client)
        clients.remove(client)
        client.close()
        nickname = nicknames[index]
        broadcast(f'{nickname} left the chat!'.encode('ascii'))
        nicknames.remove(nickname)
        
        # If admin leaves, reset admin
        global admin
        if nickname == admin:
            admin = None
            if nicknames:  # If there are still users, make first one admin
                admin = nicknames[0]
                admin_index = nicknames.index(admin)
                admin_client = clients[admin_index]
                admin_client.send(f'You are now the admin!'.encode('ascii'))
                broadcast(f'{admin} is now the admin!'.encode('ascii'))
        
def receive():
    while True:
        client, address = server.accept()
        print(f"Connected with {str(address)}")
        
        client.send('NICK'.encode('ascii')) 
        nickname = client.recv(1024).decode('ascii')
        
        # First user becomes admin
        global admin
        if admin is None:
            admin = nickname
            client.send('You are the admin! Use /kick <nickname> to remove users.'.encode('ascii'))
            print(f'{nickname} is now the admin!')
        else:
            client.send('Connected to the server!'.encode('ascii'))
        
        nicknames.append(nickname)
        clients.append(client)
        
        print(f'Nickname of the client is {nickname}!')
        join_message = f'{nickname} joined the chat!' + (' (Admin)' if nickname == admin else '')
        broadcast(join_message.encode('ascii'))
        
        thread = threading.Thread(target=handle, args=(client,))
        thread.start()

print("Server is listening.....")
receive()