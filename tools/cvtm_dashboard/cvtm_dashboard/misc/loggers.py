
# 
# @file logger.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-11-04
# 

from datetime import datetime
import threading


class Logger:
	def __init__(self) -> None:
		self._enabled: bool = False

	def enabled(self) -> bool:
		return self._enabled

	def enable(self) -> None:
		self._enabled = True

	def disable(self) -> None:
		self._enabled = False

	def log(self, message: str) -> None:
		pass

	def info(self, message: str) -> None:
		pass

	def warn(self, message: str) -> None:
		pass

	def error(self, message: str) -> None:
		pass


class TerminalLogger(Logger):
	def __init__(self) -> None:
		super().__init__()
		self._lock: threading.Lock = threading.Lock()

	def log(self, message: str) -> None:
		with self._lock:
			if self.enabled():
				timestamp: str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
				print(f'[\033[36m{timestamp}\033[0m] {message}')

	def info(self, message: str) -> None:
		self.log(f'\033[92minfo\033[0m: {message}')

	def warn(self, message: str) -> None:
		self.log(f'\033[93mwarn\033[0m: {message}')

	def error(self, message: str) -> None:
		self.log(f'\033[91merror\033[0m: {message}')


class FileLogger(Logger):
	def __init__(self) -> None:
		super().__init__()
		self._lock: threading.Lock = threading.Lock()
		self._file = None

	def enable(self) -> None:
		with self._lock:
			if self._file is None:
				file_path: str = datetime.now().strftime('./%Y-%m-%d_%H-%M-%S.log')
				self._file = open(file_path, 'wt')
				if not self._file.closed:
					super().enable()
			else:
				super().enable()

	def disable(self) -> None:
		with self._lock:
			if self._file is not None:
				self._file.close()
				self._file = None
				super().disable()
			else:
				super().disable()

	def log(self, message: str) -> None:
		with self._lock:
			if self._file is not None:
				if self.enabled():
					self._file.write(f'{message}\n')

	def info(self, message: str) -> None:
		self.log(f'info: {message}')

	def warn(self, message: str) -> None:
		self.log(f'warn: {message}')

	def error(self, message: str) -> None:
		self.log(f'error: {message}')


class Loggers:
	_loggers: list[Logger] = [
		TerminalLogger(),
		FileLogger(),
	]

	@staticmethod
	def bind(logger: Logger) -> None:
		Loggers._loggers.append(logger)

	@staticmethod
	def enable() -> None:
		for logger in Loggers._loggers:
			logger.enable()

	@staticmethod
	def disable() -> None:
		for logger in Loggers._loggers:
			logger.disable()

	@staticmethod
	def enable_terminal() -> None:
		Loggers._loggers[0].enable()

	@staticmethod
	def disable_terminal() -> None:
		Loggers._loggers[0].disable()

	@staticmethod
	def enable_file() -> None:
		Loggers._loggers[1].enable()

	@staticmethod
	def disable_file() -> None:
		Loggers._loggers[1].disable()

	@staticmethod
	def enable_consoles() -> None:
		for logger in Loggers._loggers[2:]:
			logger.enable()

	@staticmethod
	def disable_consoles() -> None:
		for logger in Loggers._loggers[2:]:
			logger.disable()

	@staticmethod
	def log(message: str) -> None:
		for logger in Loggers._loggers:
			logger.log(message)

	@staticmethod
	def info(message: str) -> None:
		for logger in Loggers._loggers:
			logger.info(message)

	@staticmethod
	def warn(message: str) -> None:
		for logger in Loggers._loggers:
			logger.warn(message)

	@staticmethod
	def error(message: str) -> None:
		for logger in Loggers._loggers:
			logger.error(message)
