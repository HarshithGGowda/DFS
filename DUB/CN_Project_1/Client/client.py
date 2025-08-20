import socket
import os
import ssl
import sys
import signal

def handle_termination(signum, frame):
    print("Terminating the client...")
    sys.exit(0)

def upload_file_to_server(filename, server_address):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return
    
    with open(filename, 'r') as file:
        file_data = file.read()
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        context.check_hostname = False  
        context.verify_mode = ssl.CERT_NONE  
        with context.wrap_socket(client_socket, server_side=False, server_hostname="server_hostname") as secure_socket:
            secure_socket.connect(server_address)
            secure_socket.send(f"PUT {filename} {file_data}".encode())
            response = secure_socket.recv(1024).decode()
            print(response)

    print("Closing the connection.")


def download_file_from_server(filename, server_addresses):
    if not server_addresses:
        print("Error: No valid server addresses provided.")
        return

    file_found = False

    for server_address in server_addresses:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            with context.wrap_socket(client_socket, server_side=False, server_hostname="server_hostname") as secure_socket:
                try:
                    secure_socket.connect(server_address)
                    secure_socket.send(f"GET {filename}".encode())
                    response = secure_socket.recv(1024).decode()

                    if response != "File not found in any server directory":
                        file_found = True
                        print(f"Downloaded file '{filename}' from server {server_address}:")
                        print(response)

                        save_path = f"downloaded_{filename}"
                        with open(save_path, 'w') as save_file:
                            save_file.write(response)

                        print(f"Saved file as '{save_path}'")
                        break  # Break out of the loop after successful download

                except Exception as e:
                    print(f"Error downloading from server {server_address}: {e}")

    if not file_found:
        print(f"File '{filename}' does not exist on any server.")



def check_file_existence(filename, server_address):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        with context.wrap_socket(client_socket, server_hostname="server_hostname") as secure_socket:
            try:
                if not isinstance(server_address, tuple):
                    raise ValueError("Invalid server_address format. It should be a tuple.")

                secure_socket.settimeout(5)  # Set a timeout for the socket
                secure_socket.connect(server_address)
                secure_socket.send(f"GET {filename}".encode())
                response = secure_socket.recv(1024).decode()
                return response != "File not found in any server directory"
            except socket.timeout:
                print("Timeout occurred. Please try again.")
                return None  # Return None in case of a timeout
            except (ConnectionRefusedError, ValueError) as e:
                print(f"Error: {e}")
                return False




if __name__ == "__main__":
    server_ip = "10.1.0.115" 
    server_ports = [8000, 8001] 

    signal.signal(signal.SIGINT, handle_termination)

    while True:
        print("\n1. Upload file to server")
        print("2. Download file from server")
        print("3. Exit")
        choice = input("Enter your choice (1, 2, or 3): ")

        if choice == "1":
            filename = input("Enter the filename to upload: ")
            upload_file_to_server(filename, (server_ip, server_ports[0]))  
        elif choice == "2":
            filename = input("Enter the filename to download: ")
            result = download_file_from_server(filename, [(server_ip, port) for port in server_ports])
            if result is None:  # Handle timeout case
                continue
        elif choice == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice.")