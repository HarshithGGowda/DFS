import socket
import os

def upload_file_to_server(filename, server_address):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return
    
    with open(filename, 'r') as file:
        file_data = file.read()
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(server_address)
        client_socket.send(f"PUT {filename} {file_data}".encode())
        response = client_socket.recv(1024).decode()
        print(response)

def download_file_from_server(filename, server_address):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect(server_address)
        client_socket.send(f"GET {filename}".encode())
        response = client_socket.recv(1024).decode()
        if response == "File not found":
            choice = input("File not found on server. Do you want to upload it? (yes/no): ")
            client_socket.send(choice.lower().encode())
            if choice.lower() == 'yes':
                with open(filename, 'r') as file:
                    file_data = file.read()
                client_socket.send(file_data.encode())
                print(f"Uploaded file '{filename}' to server")
            else:
                print("No file uploaded.")
        else:
            file_data = response
            file_path = os.path.join(os.getcwd(), filename)
            with open(file_path, 'w') as file:
                file.write(file_data)
            print(f"Downloaded file '{filename}' from server")

if __name__ == "__main__":
    server_ip = "10.14.143.2"  # Replace with your actual server IP address
    server_port = 8000  # Assuming server is running on port 8000
    server_address = (server_ip, server_port)

    while True:
        print("\n1. Upload file to server")
        print("2. Download file from server")
        print("3. Exit")
        choice = input("Enter your choice (1, 2, or 3): ")

        if choice == "1":
            filename = input("Enter the filename to upload: ")
            upload_file_to_server(filename, server_address)
        elif choice == "2":
            filename = input("Enter the filename to download: ")
            download_file_from_server(filename, server_address)
        elif choice == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice.")
