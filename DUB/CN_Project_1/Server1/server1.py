import socket
import os
import signal
import sys

def handle_termination(signum, frame):
    print("Terminating the server...")
    sys.exit(0)

def handle_client(client_socket, address):
    while True:
        try:
            request = client_socket.recv(1024).decode()

            if not request:
                print(f"Client {address} disconnected")
                break
            
            command, filename, *data = request.split()
            
            if command == "PUT":
                file_data = " ".join(data)
                file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
                with open(file_path, 'w') as file:
                    file.write(file_data)
                
                client_socket.send("File uploaded successfully".encode())
                print(f"Uploaded file '{filename}' from client {address}")
                
                replicate_file(filename, file_data)
                
            elif command == "GET":
                file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
                if os.path.exists(file_path):
                    with open(file_path, 'r') as file:
                        file_content = file.read()
                    client_socket.send(file_content.encode())
                    print(f"Sent file '{filename}' to client {address}")
                else:
                    client_socket.send("File not found in any server directory".encode())
        
        except Exception as e:
            print(f"Error handling client request: {e}")
            break
    
    client_socket.close()

def replicate_file(filename, file_data):
    for port in [8001]:  
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as replication_socket:
            replication_socket.connect(('192.168.175.96', port))
            replication_socket.send(f"PUT {filename} {file_data}".encode())
            replication_socket.recv(1024).decode()  # Wait for response

def start_server(port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('192.168.175.96', port))
    server_socket.listen(5)
    print(f"Server listening on port {port}...")

    while True:
        client_socket, address = server_socket.accept()
        print(f"Connection from {address}")
        handle_client(client_socket, address)

if __name__ == "__main__":
    server_port = 8000
    signal.signal(signal.SIGINT, handle_termination)
    start_server(server_port)
