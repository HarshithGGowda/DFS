# client.py

import socket
import os

def upload_file_to_servers(filename, server_addresses):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return
    
    file_size = os.path.getsize(filename)
    part_size = 1024  # Split file into parts of 1 KB each

    with open(filename, 'r') as file:
        file_data = file.read()

    total_parts = file_size // part_size + (1 if file_size % part_size != 0 else 0)
    
    for part_num, server_address in enumerate(server_addresses, start=1):
        start_idx = (part_num - 1) * part_size
        end_idx = min(part_num * part_size, file_size)
        part_data = file_data[start_idx:end_idx]

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.connect(server_address)
            client_socket.send(f"PUT {filename} {part_num} {total_parts} {part_data}".encode())
            response = client_socket.recv(1024).decode()
            print(response)

def download_file_from_servers(filename, server_addresses):
    file_data_parts = {}
    total_parts = len(server_addresses)
    
    for part_num in range(1, total_parts + 1):
        for server_address in server_addresses:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                client_socket.connect(server_address)
                client_socket.send(f"GET {filename} {part_num} {total_parts}".encode())
                response = client_socket.recv(1024).decode()
                if response != "File part not found":
                    file_data_parts[part_num] = response
                    break

    if len(file_data_parts) != total_parts:
        print(f"Error: Could not retrieve all file parts from servers.")
    else:
        file_data = "".join(file_data_parts[part_num] for part_num in range(1, total_parts + 1))
        with open(filename, 'w') as file:
            file.write(file_data)
        print(f"Downloaded file '{filename}' from servers")

if __name__ == "__main__":
    server_ips = ["10.14.143.2", "10.14.143.2"]  # Replace with your actual server IP addresses
    server_ports = [8000, 8001]  # Assuming servers are running on ports 8000 and 8001
    server_addresses = [(ip, port) for ip, port in zip(server_ips, server_ports)]

    while True:
        print("\n1. Upload file to servers")
        print("2. Download file from servers")
        print("3. Exit")
        choice = input("Enter your choice (1, 2, or 3): ")

        if choice == "1":
            filename = input("Enter the filename to upload: ")
            upload_file_to_servers(filename, server_addresses)
        elif choice == "2":
            filename = input("Enter the filename to download: ")
            download_file_from_servers(filename, server_addresses)
        elif choice == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice.")
