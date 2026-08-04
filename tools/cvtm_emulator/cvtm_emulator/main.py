
# 
# @file main.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-11-10
# 

import threading
import socket
import time


def generate_serial_number() -> int:
	import random
	serial_number: int = random.getrandbits(32)
	return serial_number


def serial_number_to_hex_string(serial_number: int) -> str:
	serial_number_as_bytes: bytes = serial_number.to_bytes(4, f'big', signed=False)
	serial_number_as_hex_string: str = serial_number_as_bytes.hex().upper().zfill(8)
	return serial_number_as_hex_string


def create_emulator(index: int) -> None:
	serial_number = generate_serial_number()
	thread: threading.Thread = threading.Thread(target=connect_and_send, args=(index, serial_number), daemon=True)
	thread.start()


def connect_and_send(index: int, serial_number: int) -> None:
	server_address: tuple[str, int] = (f'127.0.0.1', 25001)
	retry_interval: int = 2

	while True:
		try:
			with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
				sock.connect(server_address)
				print(f'{index}: connected to {server_address}')

				packet: bytes = serial_number.to_bytes(4, f'big', signed=False)
				print(packet)
				sock.sendall(packet)
				time.sleep(1)

				# import random
				# lifetime = int(random.random() + 10)
				# for _ in range(0, lifetime):
				while True:
					packet: bytes = \
						0x55.to_bytes(1, f'big', signed=False) + \
						serial_number.to_bytes(4, f'big', signed=False) + \
						0x00.to_bytes(1, f'big', signed=False) + \
						0x00.to_bytes(1, f'big', signed=False) + \
						0xBABECAFE.to_bytes(4, f'big', signed=False)
					sock.sendall(packet)
					print(f'{index}: sent: {packet}, {serial_number_to_hex_string(serial_number)}')
					time.sleep(1)
				sock.close()
		except (socket.error, ConnectionResetError):
			print(f'{index}: disconnected, retrying connection in {retry_interval} seconds...')
			time.sleep(retry_interval)


def main() -> int:
	for index in range(0, 3):
		create_emulator(index)
	while True:
		pass
	return 0


if __name__ == f'__main__':
	exit(main())
