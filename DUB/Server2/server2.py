# server2.py

import socket

# Dictionary to store uploaded file parts and their contents
uploaded_file_parts = {}

def handle_client(client_socket, address):
    while True:
        try:
            request = client_socket.recv(1024).decode()

            if not request:
                print(f"Client {address} disconnected")
                break
            
            command, filename, part_num, total_parts, *data = request.split()
            part_num = int(part_num)
            total_parts = int(total_parts)
            
            if command == "PUT":
                file_part_data = " ".join(data)
                
                # Update or add the file part in the uploaded_file_parts dictionary
                uploaded_file_parts[(filename, part_num)] = file_part_data
                
                client_socket.send(f"File part {part_num}/{total_parts} uploaded successfully".encode())
                print(f"Uploaded file part {part_num}/{total_parts} of '{filename}' from client {address}")
            
            elif command == "GET":
                if (filename, part_num) in uploaded_file_parts:
                    # Send the file part data to client
                    client_socket.send(uploaded_file_parts[(filename, part_num)].encode())
                    print(f"Sent file part {part_num}/{total_parts} of '{filename}' to client {address}")
                else:
                    client_socket.send("File part not found".encode())
        
        except Exception as e:
            print(f"Error handling client request: {e}")
            break
    
    client_socket.close()

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('10.14.143.2', 8001))
    server_socket.listen(5)
    print("Server 2 listening on port 8001...")

    while True:
        client_socket, address = server_socket.accept()
        print(f"Connection from {address}")
        handle_client(client_socket, address)

if __name__ == "__main__":
    start_server()
