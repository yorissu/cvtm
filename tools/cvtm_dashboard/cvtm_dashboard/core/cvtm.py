
# 
# @file cvtm.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-11-02
# 

import misc
import core
import core.cvtm
import core.transceiver

import threading
import ipaddress
import hashlib
import psutil
import socket
import random
import time


TCP_PORT: int = 25002
UDP_BROADCAST_IP: str = f'0.0.0.0'
UDP_PORT: int = 25001
ENTRY_PHRASE: str = f'hello, cvtm meter would like to join the party.'
EXPECTED_RESPONSE: str = f'welcome to the party!'
RETRY_INTERVAL: int = 5


class MetricType:
	uptime     : int = 0
	faults     : int = 1
	current    : int = 2
	voltage    : int = 3
	temperature: int = 4
	power      : int = 5


class MetricFactor:
	uptime     : float = 0.001
	faults     : float = 1.0
	current    : float = 0.001
	voltage    : float = 0.001
	temperature: float = 0.01
	power      : float = 1.0


class MetricBounds:
	uptime     : tuple[float, float] = (    0.0, float((1 << 32)) / 1000)
	faults     : tuple[float, float] = (    0.0,        float((1 << 16)))
	current    : tuple[float, float] = (  -30.0,                    30.0)
	voltage    : tuple[float, float] = (  -30.0,                    30.0)
	temperature: tuple[float, float] = (  -20.0,                   120.0)
	power      : tuple[float, float] = (-1000.0,                  1000.0)


class MetricFormat:
	uptime     : float = 3
	faults     : float = 0
	current    : float = 3
	voltage    : float = 3
	temperature: float = 2
	power      : float = 0


class MetricDescriptor:
	def __init__(self, metric_type: int, metric_factor: float, metric_bounds: tuple[float, float], metric_format: int, metric_name: str, metric_units: str) -> None:
		self.metric_type  : int                 = metric_type
		self.metric_factor: float               = metric_factor
		self.metric_bounds: tuple[float, float] = metric_bounds
		self.metric_format: int                 = metric_format
		self.metric_name  : str                 = metric_name
		self.metric_units : str                 = metric_units


class Metrics:
	metrics_descriptors: dict[int, MetricDescriptor] = {
		MetricType.uptime     : MetricDescriptor(MetricType.uptime     , MetricFactor.uptime     , MetricBounds.uptime     , MetricFormat.uptime     , f'uptime'     , f's' ),
		MetricType.faults     : MetricDescriptor(MetricType.faults     , MetricFactor.faults     , MetricBounds.faults     , MetricFormat.faults     , f'faults'     , f''  ),
		MetricType.current    : MetricDescriptor(MetricType.current    , MetricFactor.current    , MetricBounds.current    , MetricFormat.current    , f'current'    , f'A' ),
		MetricType.voltage    : MetricDescriptor(MetricType.voltage    , MetricFactor.voltage    , MetricBounds.voltage    , MetricFormat.voltage    , f'voltage'    , f'V' ),
		MetricType.temperature: MetricDescriptor(MetricType.temperature, MetricFactor.temperature, MetricBounds.temperature, MetricFormat.temperature, f'temperature', f'°C'),
		MetricType.power      : MetricDescriptor(MetricType.power      , MetricFactor.power      , MetricBounds.power      , MetricFormat.power      , f'power'      , f'W' ),
	}

	def __init__(self) -> None:
		self._metrics: dict[int, int] = {
			MetricType.uptime     : 0,
			MetricType.faults     : 0,
			MetricType.current    : 0,
			MetricType.voltage    : 0,
			MetricType.temperature: 0,
			MetricType.power      : 0,
		}
		self._lock: threading.Lock = threading.Lock()

	def set_metric_value(self, metric_type: MetricType, raw_value: int) -> None:
		with self._lock:
			if metric_type in self._metrics:
				self._metrics[metric_type] = raw_value

	def get_metric_value(self, metric_type: MetricType) -> tuple[bool, int]:
		with self._lock:
			if metric_type in self._metrics:
				return (True, self._metrics[metric_type])
			else:
				return (False, 0)

	def get_factored_metric_value(self, metric_type: MetricType) -> tuple[bool, float]:
		with self._lock:
			if metric_type in self._metrics:
				return (True, self._metrics[metric_type] * Metrics.metrics_descriptors[metric_type].metric_factor)
			else:
				return (False, 0.0)


class Meter:
	def __init__(self, cvtm, serial_number: int, tcp_transceiver: core.transceiver.TcpTransceiver) -> None:
		self._cvtm: core.CVTM = cvtm
		self._serial_number: int = serial_number
		self._tcp_transceiver: core.TcpTransceiver = tcp_transceiver
		self._timeout_time_in_ms: int = 5000

		self._color: bytearray = bytearray([0xFF, 0xFF, 0xFF])
		self._is_running: bool = True
		self._is_paused: bool = False

		self._metrics: Metrics = Metrics()
		self.transmit_packet(core.Packet.create_req_color_packet(self._serial_number))

		self._thread: threading.Thread = threading.Thread(target=self._update, daemon=True)
		self._thread.start()

	def generate_color_from_serial_number(self) -> bytearray:
		serial_number_str: str = hex(self._serial_number)[2:].upper()
		hash_object: hashlib._Hash = hashlib.sha256(serial_number_str.encode())
		hash_hex: str = hash_object.hexdigest()
		hash_int: int = int(hash_hex[:6], 16)
		r: int = ((((hash_int >> 16) & 0xFF) + 255) // 2) & 0xFF
		g: int = ((((hash_int >>  8) & 0xFF) + 255) // 2) & 0xFF
		b: int = ((((hash_int >>  0) & 0xFF) + 255) // 2) & 0xFF
		return bytearray([r, g, b])

	def _update(self) -> None:
		start_time: float = time.time()
		while self._is_running:
			received, packet = self._tcp_transceiver.receive_packet()
			if received:
				misc.Loggers.info(f'meter: received a packet with meter: Meter[serial_number: {self._serial_number}].')
				if packet.serial_number != self._serial_number:
					break

				self._process_packet(packet)
				start_time: float = time.time()

			req_metrics_packet: core.Packet = core.Packet.create_req_metrics_packet(self._serial_number)
			self._tcp_transceiver.transmit_packet(req_metrics_packet)

			delta_time_in_ms: int = int(time.time() - start_time) * 1000
			if delta_time_in_ms >= self._timeout_time_in_ms:
				break

			misc.Loggers.info(f'meter {self._serial_number}: finished an update tick: Meter[serial_number: {self._serial_number}].')
			_, poll_rate_in_ms = self._cvtm.get_setting_value(core.SettingType.poll_rate_in_ms)
			threading.Event().wait(poll_rate_in_ms / 1000)
		self.destroy()

	def _process_packet(self, packet: core.transceiver.Packet) -> None:
		if packet.packet_type == core.PacketType.get_metrics:
			uptime_as_bytes: bytes = packet.payload[0:4]
			uptime: int = int.from_bytes(uptime_as_bytes, f'big', signed=False)

			faults_as_bytes: bytes = packet.payload[4:6]
			faults: int = int.from_bytes(faults_as_bytes, f'big', signed=False)

			current_as_bytes: bytes = packet.payload[6:8]
			current: int = int.from_bytes(current_as_bytes, f'big', signed=True)

			voltage_as_bytes: bytes = packet.payload[8:10]
			voltage: int = int.from_bytes(voltage_as_bytes, f'big', signed=True)

			temperature_as_bytes: bytes = packet.payload[10:12]
			temperature: int = int.from_bytes(temperature_as_bytes, f'big', signed=True)

			self._metrics.set_metric_value(MetricType.uptime     , uptime     )
			self._metrics.set_metric_value(MetricType.faults     , faults     )
			self._metrics.set_metric_value(MetricType.current    , current    )
			self._metrics.set_metric_value(MetricType.voltage    , voltage    )
			self._metrics.set_metric_value(MetricType.temperature, temperature)
			status1, factored_current = self._metrics.get_factored_metric_value(MetricType.current)
			status2, factored_voltage = self._metrics.get_factored_metric_value(MetricType.voltage)
			if status1 and status2:
				power: int = int(factored_current * factored_voltage)
				self._metrics.set_metric_value(MetricType.power, power)
			else:
				self._metrics.set_metric_value(MetricType.power, 0)
		elif packet.packet_type == core.PacketType.get_color:
			self._color = packet.payload[0:3]

	def pause(self) -> None:
		self._is_paused = True

	def resume(self) -> None:
		self._is_paused = False

	def is_running(self) -> bool:
		return self._is_running

	def is_paused(self) -> bool:
		return self._is_paused

	def destroy(self) -> None:
		if self._is_running:
			self._tcp_transceiver.close(shutdown_remote=True)
			self._is_running = False

	def get_serial_number(self) -> int:
		return self._serial_number

	def get_color(self) -> bytearray:
		return self._color

	def get_color_str(self) -> str:
		color: bytearray = self.get_color()
		return f'#{color[0]:02X}{color[1]:02X}{color[2]:02X}'

	def get_metric_value(self, metric_type: int) -> tuple[bool, int]:
		return self._metrics.get_metric_value(metric_type)

	def get_factored_metric_value(self, metric_type: int) -> tuple[bool, float]:
		return self._metrics.get_factored_metric_value(metric_type)

	def transmit_packet(self, packet: core.transceiver.Packet) -> None:
		self._tcp_transceiver.transmit_packet(packet, False)


class MeterEmulator:
	def __init__(self) -> None:
		self._serial_number: int = self._generate_serial_number()

		self._metrics: Metrics = Metrics()
		self._color: bytearray = bytearray([0xFF, 0xFF, 0xFF])

		self._current_baseline    : float = 0.0
		self._voltage_baseline    : float = 0.0
		self._temperature_baseline: float = 0.0

		self._current_noise    : list[float] = [-5.0, 5.0]
		self._voltage_noise    : list[float] = [-5.0, 5.0]
		self._temperature_noise: list[float] = [-5.0, 5.0]

		self._current_offset: float = random.uniform(-5.0, 5.0)

		self._is_running: bool = True
		self._thread: threading.Thread = threading.Thread(target=self._update, daemon=True)
		self._thread.start()

	def _generate_serial_number(self) -> int:
		serial_number: int = random.getrandbits(32)
		return serial_number

	def _calculate_broadcast(self, ip: str, netmask: str) -> str:
		ip_int: int = int(ipaddress.IPv4Address(ip))
		netmask_int: int = int(ipaddress.IPv4Address(netmask))
		broadcast_int: int = ip_int | (~netmask_int & 0xFFFFFFFF)
		return str(ipaddress.IPv4Address(broadcast_int))

	def _get_broadcast_ip(self, interface: str = None) -> str:
		try:
			net_if_addrs: dict[str, list[psutil.snicaddr]] = psutil.net_if_addrs()
			if interface:
				if interface in net_if_addrs:
					for addr in net_if_addrs[interface]:
						if addr.family == socket.AF_INET:
							if addr.broadcast:
								return addr.broadcast
							else:
								return self._calculate_broadcast(addr.address, addr.netmask)
			else:
				for _, addrs in net_if_addrs.items():
					for addr in addrs:
						if addr.family == socket.AF_INET:
							if addr.broadcast:
								return addr.broadcast
							else:
								return self._calculate_broadcast(addr.address, addr.netmask)
			return f'255.255.255.255'
		except:
			return f'255.255.255.255'

	def _update(self) -> None:
		while self._is_running:
			try:
				udp_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
				udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
				cvtm_address: str | None = None
				while cvtm_address is None:
						udp_socket.sendto(ENTRY_PHRASE.encode(), (self._get_broadcast_ip(list(psutil.net_if_addrs().keys())), UDP_PORT))
						udp_socket.settimeout(RETRY_INTERVAL)
						data, address = udp_socket.recvfrom(1024)
						message = data.decode().strip()
						if message == EXPECTED_RESPONSE:
							cvtm_address = address[0]
				udp_socket.close()
			except:
				continue

			start_time: float = time.time()
			try:
				tcp_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
				tcp_socket.connect((cvtm_address, TCP_PORT))
			except:
				continue

			self._tcp_transceiver: core.TcpTransceiver = core.TcpTransceiver(tcp_socket, 100, 100)
			connect_packet: core.Packet = core.Packet.create_connect_packet(self._serial_number)
			self._tcp_transceiver.transmit_packet(connect_packet, immediate=True)

			idling_time: float = time.time()

			while True:
				if not self._is_running:
					break

				if not self._tcp_transceiver.is_running():
					break

				if int((time.time() - idling_time) * 1000) >= (5000 + 1000):
					break

				received, packet = self._tcp_transceiver.receive_packet()
				if received:
					if packet.serial_number != self._serial_number:
						success, faults = self._metrics.get_metric_value(MetricType.faults)
						if success:
							self._metrics.set_metric_value(MetricType.faults, faults + 1)
						break

					idling_time = time.time()
					self._process_packet(packet)

				uptime_value     : float = time.time() - start_time
				current_value    : float = self._current_baseline     + random.uniform(self._current_noise[0]    , self._current_noise[1]    ) + self._current_offset
				voltage_value    : float = self._voltage_baseline     + random.uniform(self._voltage_noise[0]    , self._voltage_noise[1]    )
				temperature_value: float = self._temperature_baseline + random.uniform(self._temperature_noise[0], self._temperature_noise[1])

				if current_value < core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[0]:
					current_value = core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[0]
				elif current_value > core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[1]:
					current_value = core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[1]

				if voltage_value < core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[0]:
					voltage_value = core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[0]
				elif voltage_value > core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[1]:
					voltage_value = core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[1]

				if temperature_value < core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[0]:
					temperature_value = core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[0]
				elif temperature_value > core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[1]:
					temperature_value = core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[1]

				uptime_value_int     : int = int(uptime_value      / core.MetricFactor.uptime     )
				current_value_int    : int = int(current_value     / core.MetricFactor.current    )
				voltage_value_int    : int = int(voltage_value     / core.MetricFactor.voltage    )
				temperature_value_int: int = int(temperature_value / core.MetricFactor.temperature)

				self._metrics.set_metric_value(MetricType.uptime     , uptime_value_int     )
				self._metrics.set_metric_value(MetricType.current    , current_value_int    )
				self._metrics.set_metric_value(MetricType.voltage    , voltage_value_int    )
				self._metrics.set_metric_value(MetricType.temperature, temperature_value_int)

				threading.Event().wait(0.1)

			self._tcp_transceiver.close(shutdown_remote=True)
			threading.Event().wait(3)

		self.destroy()

	def _process_packet(self, packet: core.transceiver.Packet) -> None:
		if packet.packet_type == core.PacketType.req_metrics:
			uptime_status     , uptime      = self._metrics.get_metric_value(MetricType.uptime     )
			faults_status     , faults      = self._metrics.get_metric_value(MetricType.faults     )
			current_status    , current     = self._metrics.get_metric_value(MetricType.current    )
			voltage_status    , voltage     = self._metrics.get_metric_value(MetricType.voltage    )
			temperature_status, temperature = self._metrics.get_metric_value(MetricType.temperature)

			if uptime_status and faults_status and current_status and voltage_status and temperature_status:
				self._tcp_transceiver.transmit_packet(core.Packet.create_get_metrics_packet(
					self._serial_number, uptime, faults, current, voltage, temperature
				))
		elif packet.packet_type == core.PacketType.req_color:
			self._tcp_transceiver.transmit_packet(core.Packet.create_get_color_packet(self._serial_number, self._color))
		elif packet.packet_type == core.PacketType.set_color:
			self._color = packet.payload[0:3]
			self._tcp_transceiver.transmit_packet(core.Packet.create_ping_packet(self._serial_number))
		elif packet.packet_type == core.PacketType.reset_current:
			status, current = self._metrics.get_factored_metric_value(MetricType.current)
			if status:
				self._current_offset += -current
			self._tcp_transceiver.transmit_packet(core.Packet.create_ping_packet(self._serial_number))

	def destroy(self) -> None:
		self._is_running = False

	def get_serial_number(self) -> int:
		return self._serial_number

	def get_color(self) -> bytearray:
		return self._color

	def get_color_str(self) -> str:
		color: bytearray = self.get_color()
		return f'#{color[0]:02x}{color[1]:02x}{color[2]:02x}'

	def set_current(self, current: float) -> None:
		self._current_baseline = current

	def set_voltage(self, voltage: float) -> None:
		self._voltage_baseline = voltage

	def set_temperature(self, temperature: float) -> None:
		self._temperature_baseline = temperature

	def set_current_noise(self, noise: list[float]) -> None:
		self._current_noise = noise

	def set_voltage_noise(self, noise: list[float]) -> None:
		self._voltage_noise = noise

	def set_temperature_noise(self, noise: list[float]) -> None:
		self._temperature_noise = noise


class SettingType:
	poll_rate_in_ms  : int = 0
	sampling_capacity: int = 1


class SettingBounds:
	poll_rate_in_ms  : tuple[int, int] = (300, 2000)
	sampling_capacity: tuple[int, int] = ( 50,  500)


class SettingDefault:
	poll_rate_in_ms  : int = 500
	sampling_capacity: int = 250


class SettingDescriptor:
	def __init__(self, setting_type: int, setting_bounds: tuple[int, int], setting_default: int, setting_name: str) -> None:
		self.setting_type   : int             = setting_type
		self.setting_bounds : tuple[int, int] = setting_bounds
		self.setting_default: int             = setting_default
		self.setting_name   : str             = setting_name


class Settings:
	settings_descriptors: dict[int, SettingDescriptor] = {
		SettingType.poll_rate_in_ms  : SettingDescriptor(SettingType.poll_rate_in_ms  , SettingBounds.poll_rate_in_ms  , SettingDefault.poll_rate_in_ms  , f'poll rate in ms'  ),
		SettingType.sampling_capacity: SettingDescriptor(SettingType.sampling_capacity, SettingBounds.sampling_capacity, SettingDefault.sampling_capacity, f'sampling capacity'),
	}

	def __init__(self) -> None:
		self._settings: dict[int, int] = {
			SettingType.poll_rate_in_ms  : SettingDefault.poll_rate_in_ms  ,
			SettingType.sampling_capacity: SettingDefault.sampling_capacity,
		}
		self._lock: threading.Lock = threading.Lock()

	def set_setting_value(self, setting_type: SettingType, raw_value: int) -> None:
		with self._lock:
			if setting_type in self._settings and setting_type in Settings.settings_descriptors:
				setting_descriptor: SettingDescriptor = Settings.settings_descriptors[setting_type]
				if setting_descriptor.setting_bounds[0] <= raw_value <= setting_descriptor.setting_bounds[1]:
					self._settings[setting_type] = raw_value

	def get_setting_value(self, setting_type: SettingType) -> tuple[bool, int]:
		with self._lock:
			if setting_type in self._settings:
				return (True, self._settings[setting_type])
			else:
				return (False, 0)


class CVTM:
	def __init__(self) -> None:
		self._settings: Settings = Settings()

		self._meters: dict[int, Meter] = {}
		self._meters_lock: threading.Lock = threading.Lock()

		self._meter_emulators: dict[int, MeterEmulator] = {}
		self._meter_emulators_lock: threading.Lock = threading.Lock()

		self._udp_listener_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
		self._udp_listener_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
		self._udp_listener_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
		self._udp_listener_socket.bind((f'', UDP_PORT))

		self._tcp_listener_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		self._tcp_listener_socket.bind((f'', TCP_PORT))
		self._tcp_listener_socket.listen(16)

		self._udp_listener_thread: threading.Thread = threading.Thread(target=self._update_udp_listener_socket, daemon=True)
		self._udp_listener_thread.start()

		self._tcp_listener_thread: threading.Thread = threading.Thread(target=self._update_tcp_listener_socket, daemon=True)
		self._tcp_listener_thread.start()

		self._thread: threading.Thread = threading.Thread(target=self._update, daemon=True)
		self._thread.start()

	def _update(self) -> None:
		try:
			while True:
				with self._meters_lock:
					non_running_meters_serial_numbers: list[int] = [serial_number for serial_number, meter in self._meters.items() if not meter.is_running()]

				for serial_number in non_running_meters_serial_numbers:
					self.remove_meter(serial_number)

				threading.Event().wait(0.1)
		except:
			pass

	def _update_udp_listener_socket(self) -> None:
		entry_phrase = f'hello, cvtm meter would like to join the party.'
		while True:
			data, address = self._udp_listener_socket.recvfrom(1024)
			received_phrase: str = data.decode().strip()
			if received_phrase == entry_phrase:
				self._udp_listener_socket.sendto(f'welcome to the party!'.encode(), address)
			threading.Event().wait(0.25)

	def _update_tcp_listener_socket(self) -> None:
		while True:
			client_socket, client_address = self._tcp_listener_socket.accept()
			misc.Loggers.info(f'accepted new connection from {client_address}.')

			try:
				tcp_transceiver: core.TcpTransceiver = core.TcpTransceiver(client_socket, 100, 100)
				threading.Event().wait(0.1)
				received, packet = tcp_transceiver.receive_packet()

				if received:
					if packet.packet_type == core.PacketType.connect:
						self.add_meter(Meter(self, packet.serial_number, tcp_transceiver))
					else:
						tcp_transceiver.close(shutdown_remote=True)
				else:
					tcp_transceiver.close(shutdown_remote=True)
			except:
				tcp_transceiver.close(shutdown_remote=True)

			threading.Event().wait(0.1)

	def get_setting_value(self, setting_type: int) -> tuple[bool, int]:
		return self._settings.get_setting_value(setting_type)

	def set_setting_value(self, setting_type: int, raw_value: int) -> None:
		self._settings.set_setting_value(setting_type, raw_value)

	def get_meters(self) -> dict[int, Meter]:
		with self._meters_lock:
			return self._meters.copy()

	def add_meter(self, meter: Meter) -> None:
		serial_number: int = meter.get_serial_number()
		with self._meters_lock:
			if serial_number not in self._meters:
				self._meters[serial_number] = meter
				misc.Loggers.info(f'cvtm: added a meter: Meter[serial_number: {serial_number}].')

	def remove_meter(self, serial_number: int) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				self._meters[serial_number].destroy()
				del self._meters[serial_number]
				misc.Loggers.info(f'cvtm: removed meter: Meter[serial_number: {serial_number}].')

	def pause_meter(self, serial_number: int) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				self._meters[serial_number].pause()

	def resume_meter(self, serial_number: int) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				self._meters[serial_number].resume()

	def is_meter_paused(self, serial_number: int) -> bool:
		with self._meters_lock:
			assert serial_number in self._meters, f'trying to access non existing meter: {serial_number}'
			return self._meters[serial_number].is_paused()

	def any_meter_paused(self) -> bool:
		with self._meters_lock:
			serial_numbers: list[int] = list(self._meters.keys())

		for serial_number in serial_numbers:
			if self.is_meter_paused(serial_number):
				return True

		return False

	def remove_all_meters(self) -> None:
		with self._meters_lock:
			serial_numbers: list[int] = list(self._meters.keys())

		for serial_number in serial_numbers:
			self.remove_meter(serial_number)
		misc.Loggers.info(f'cvtm: removed all meters.')

	def pause_all_meters(self) -> None:
		with self._meters_lock:
			serial_numbers: list[int] = list(self._meters.keys())

		for serial_number in serial_numbers:
			self.pause_meter(serial_number)

	def resume_all_meters(self) -> None:
		with self._meters_lock:
			serial_numbers: list[int] = list(self._meters.keys())

		for serial_number in serial_numbers:
			self.resume_meter(serial_number)

	def reset_current(self, serial_number: int) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				self._meters[serial_number].transmit_packet(core.Packet.create_reset_current_packet(serial_number))

	def get_color_str(self, serial_number: int) -> str | None:
		with self._meters_lock:
			if serial_number in self._meters:
				return self._meters[serial_number].get_color_str()
			else:
				return None

	def set_color(self, serial_number: int, color: bytearray) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				meter: Meter = self._meters[serial_number]
				meter.transmit_packet(core.Packet.create_set_color_packet(serial_number, color))
				meter.transmit_packet(core.Packet.create_req_color_packet(serial_number))

	def generate_color_from_serial_number(self, serial_number: int) -> None:
		with self._meters_lock:
			if serial_number in self._meters:
				meter: Meter = self._meters[serial_number]
				meter.transmit_packet(core.Packet.create_set_color_packet(serial_number, meter.generate_color_from_serial_number()))
				meter.transmit_packet(core.Packet.create_req_color_packet(serial_number))

	def get_meter_emulators(self) -> dict[int, MeterEmulator]:
		with self._meter_emulators_lock:
			return self._meter_emulators.copy()

	def add_meter_emulator(self, meter_emulator: MeterEmulator) -> None:
		serial_number: int = meter_emulator.get_serial_number()
		with self._meter_emulators_lock:
			if serial_number not in self._meter_emulators:
				self._meter_emulators[serial_number] = meter_emulator
				misc.Loggers.info(f'cvtm: added a meter emulator: MeterEmulator[serial_number: {serial_number}].')

	def remove_meter_emulator(self, serial_number: int) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].destroy()
				del self._meter_emulators[serial_number]
				misc.Loggers.info(f'cvtm: removed meter emulator: MeterEmulator[serial_number: {serial_number}].')

	def set_meter_emulator_current(self, serial_number: int, current: float) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_current(current)

	def set_meter_emulator_voltage(self, serial_number: int, voltage: float) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_voltage(voltage)

	def set_meter_emulator_temperature(self, serial_number: int, temperature: float) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_temperature(temperature)

	def set_meter_emulator_current_noise(self, serial_number: int, noise: list[float]) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_current_noise(noise)

	def set_meter_emulator_voltage_noise(self, serial_number: int, noise: list[float]) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_voltage_noise(noise)

	def set_meter_emulator_temperature_noise(self, serial_number: int, noise: list[float]) -> None:
		with self._meter_emulators_lock:
			if serial_number in self._meter_emulators:
				self._meter_emulators[serial_number].set_temperature_noise(noise)
