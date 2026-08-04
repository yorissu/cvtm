
# 
# @file transceiver.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-11-03
# 

import threading
import socket
import queue


class PacketType:
	ping         : int = 0
	connect      : int = 1
	req_metrics  : int = 2
	get_metrics  : int = 3
	req_color    : int = 4
	get_color    : int = 5
	set_color    : int = 6
	reset_current: int = 7


class Packet:
	empty_packet_length: int = 7
	sync_byte_value: int = 0x55
	broadcast_number: int = 0

	def __init__(self, serial_number: int, packet_type: int, payload_length: int, payload: bytearray) -> None:
		self.serial_number: int = serial_number
		self.packet_type: int = packet_type
		self.payload_length: int = payload_length
		self.payload: bytearray = payload

	@staticmethod
	def create_ping_packet(serial_number: int) -> 'Packet':
		return Packet(serial_number, PacketType.ping, 0, bytearray())

	@staticmethod
	def create_connect_packet(serial_number: int) -> 'Packet':
		return Packet(serial_number, PacketType.connect, 0, bytearray())

	@staticmethod
	def create_req_metrics_packet(serial_number: int) -> 'Packet':
		return Packet(serial_number, PacketType.req_metrics, 0, bytearray())

	@staticmethod
	def create_get_metrics_packet(serial_number: int, uptime: int, faults: int, current: int, voltage: int, temperature: int) -> 'Packet':
		payload: bytearray = bytearray()
		payload.extend(uptime.to_bytes(4, f'big', signed=False))
		payload.extend(faults.to_bytes(2, f'big', signed=False))
		payload.extend(current.to_bytes(2, f'big', signed=True))
		payload.extend(voltage.to_bytes(2, f'big', signed=True))
		payload.extend(temperature.to_bytes(2, f'big', signed=True))
		return Packet(serial_number, PacketType.get_metrics, len(payload), payload)

	@staticmethod
	def create_req_color_packet(serial_number: int) -> 'Packet':
		return Packet(serial_number, PacketType.req_color, 0, bytearray())

	@staticmethod
	def create_get_color_packet(serial_number: int, color: bytearray) -> 'Packet':
		color: bytearray = color[0:3]
		return Packet(serial_number, PacketType.get_color, len(color), color)

	@staticmethod
	def create_set_color_packet(serial_number: int, color: bytearray) -> 'Packet':
		color: bytearray = color[0:3]
		return Packet(serial_number, PacketType.set_color, len(color), color)

	@staticmethod
	def create_reset_current_packet(serial_number: int) -> 'Packet':
		return Packet(serial_number, PacketType.reset_current, 0, bytearray())

	@staticmethod
	def to_bytes(packet: 'Packet') -> tuple[bool, bytearray | None]:
		if packet.payload_length != len(packet.payload):
			return (False, None)
		
		result: bytearray = bytearray()
		result.extend(Packet.sync_byte_value.to_bytes(1, f'big', signed=False))
		result.extend(packet.serial_number.to_bytes(4, f'big', signed=False))
		result.extend(packet.packet_type.to_bytes(1, f'big', signed=False))
		result.extend(packet.payload_length.to_bytes(1, f'big', signed=False))
		result.extend(packet.payload)
		return (True, result)

	@staticmethod
	def from_bytes(raw_packet: bytearray) -> tuple[bool, 'Packet | None']:
		if len(raw_packet) < Packet.empty_packet_length:
			return (False, None)

		serial_number_as_bytes: bytes = raw_packet[1:5]
		if not serial_number_as_bytes:
			return (False, None)
		serial_number: int = int.from_bytes(serial_number_as_bytes, f'big', signed=False)

		packet_type_as_bytes: bytes = raw_packet[5:6]
		if not packet_type_as_bytes:
			return (False, None)
		packet_type: int = int.from_bytes(packet_type_as_bytes, byteorder=f'big', signed=False)

		payload_length_as_bytes: bytes = raw_packet[6:7]
		if not payload_length_as_bytes:
			return (False, None)
		payload_length: int = int.from_bytes(payload_length_as_bytes, byteorder=f'big', signed=False)

		if payload_length > 0:
			if payload_length != len(raw_packet) - Packet.empty_packet_length:
				return (False, None)

			payload: bytearray = bytearray(raw_packet[7:7 + payload_length])
			if not payload:
				return (False, None)
		else:
			payload: bytearray = bytearray()

		return (True, Packet(serial_number, packet_type, payload_length, payload))


class TcpTransceiver:
	def __init__(self, tcp_socket: socket.socket, idle_rx_tick_in_ms: int, idle_tx_tick_in_ms: int) -> None:
		self._tcp_socket: socket.socket = tcp_socket
		self._idle_rx_tick_in_ms: int = idle_rx_tick_in_ms
		self._idle_tx_tick_in_ms: int = idle_tx_tick_in_ms
		self._queue_capacity: int = 32
		self._is_running: bool = True
		self._is_closing: bool = False

		self._rx_queue: queue.Queue[Packet] = queue.Queue(maxsize=self._queue_capacity)
		self._rx_thread: threading.Thread = threading.Thread(target=self._receive, daemon=True)

		self._tx_queue: queue.Queue[Packet] = queue.Queue(maxsize=self._queue_capacity)
		self._tx_thread: threading.Thread = threading.Thread(target=self._transmit, daemon=True)

		self._rx_thread.start()
		self._tx_thread.start()

	def _receive_amount_of_bytes(self, amount: int) -> tuple[bool, bytes]:
		try:
			data = bytearray()
			while len(data) < amount:
				chunk = self._tcp_socket.recv(amount - len(data))
				if not chunk:
					return (False, None)
				data.extend(bytes(chunk))
			return (True, data)
		except:
			raise Exception()

	def _receive_packet_bytes(self) -> tuple[bool, bytearray]:
		raw_packet: bytearray = bytearray()

		try:
			received, sync = self._receive_amount_of_bytes(1)
			if not received:
				return (False, None)
			sync_value: int = int.from_bytes(sync, byteorder=f'big', signed=False)
			if sync_value != Packet.sync_byte_value:
				return (False, None)
			raw_packet.extend(sync)

			received, serial_number = self._receive_amount_of_bytes(4)
			if not received:
				return (False, None)
			raw_packet.extend(serial_number)

			received, packet_type = self._receive_amount_of_bytes(1)
			if not received:
				return (False, None)
			raw_packet.extend(packet_type)

			received, payload_length = self._receive_amount_of_bytes(1)
			if not received:
				return (False, None)
			payload_length_value: int = int.from_bytes(payload_length, byteorder=f'big', signed=False)
			if payload_length_value < 0 or payload_length_value > 255:
				return (False, None)
			raw_packet.extend(payload_length)

			received, payload = self._receive_amount_of_bytes(payload_length_value)
			if not received:
				return (False, None)
			raw_packet.extend(payload)

			return (True, raw_packet)
		except:
			raise Exception()

	def _receive(self) -> None:
		while self._is_running:
			if not self._rx_queue.full():
				try:
					received, raw_packet = self._receive_packet_bytes()
					if received:
						parsed, packet = Packet.from_bytes(raw_packet)
						if parsed:
							self._rx_queue.put(packet)
				except:
					break
			threading.Event().wait(self._idle_rx_tick_in_ms / 1000)
		self.close(shutdown_remote=True)

	def _transmit(self) -> None:
		while self._is_running:
			if not self._tx_queue.empty():
				packet: Packet = self._tx_queue.get()
				converted, raw_packet = Packet.to_bytes(packet)
				if converted:
					try:
						self._tcp_socket.sendall(raw_packet)
					except:
						break
			threading.Event().wait(self._idle_tx_tick_in_ms / 1000)
		self.close(shutdown_remote=True)

	def is_running(self) -> bool:
		return self._is_running

	def close(self, shutdown_remote: bool = False) -> None:
		try:
			if shutdown_remote:
				self._tcp_socket.shutdown(socket.SHUT_RDWR)
			self._tcp_socket.close()
		except:
			pass

		self._is_running = False

	def receive_packet(self) -> tuple[bool, Packet]:
		if not self._is_running:
			return (False, None)

		if self._rx_queue.empty():
			return (False, None)

		return (True, self._rx_queue.get())

	def transmit_packet(self, packet: Packet, immediate: bool = False) -> bool:
		if not self._is_running:
			return False

		if immediate:
			converted, raw_packet = Packet.to_bytes(packet)
			if not converted:
				return False

			try:
				self._tcp_socket.sendall(raw_packet)
				return True
			except:
				return False
		else:
			if self._tx_queue.full():
				return False

			self._tx_queue.put(packet)
			return True
