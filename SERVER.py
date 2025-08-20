import socket
import os

# Dictionary to store uploaded files and their contents
uploaded_files = {}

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
                file_path = os.path.join(os.getcwd(), filename)
                with open(file_path, 'w') as file:
                    file.write(file_data)
                
                # Update or add the file in the uploaded_files dictionary
                uploaded_files[filename] = file_data
                
                client_socket.send("File uploaded successfully".encode())
                print(f"Uploaded file '{filename}' from client {address}")
            
            elif command == "GET":
                file_path = os.path.join(os.getcwd(), filename)
                if filename in uploaded_files:
                    # Send the file content from the backup
                    client_socket.send(uploaded_files[filename].encode())
                    print(f"Sent file '{filename}' to client {address}")
                else:
                    client_socket.send("File not found".encode())
        
        except Exception as e:
            print(f"Error handling client request: {e}")
            break
    
    client_socket.close()

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('10.14.143.2', 8000))
    server_socket.listen(5)
    print("Server listening on port 8000...")
    
    while True:
        client_socket, address = server_socket.accept()
        print(f"Connection from {address}")
        handle_client(client_socket, address)

if __name__ == "__main__":
    start_server()
