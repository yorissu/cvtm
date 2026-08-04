
# 
# @file configure.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-10-31
# 

import misc
import core
import pages
import pages.widgets

import customtkinter as ctkinter
import random
import math


class DashboardSettingsWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, notifications_factory: pages.widgets.NotificationFactory, parent: ctkinter.CTkFrame, width: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._notifications_factory: pages.NotificationFactory = notifications_factory
		super().__init__(parent, width, f'Dashboard Settings', bottom_padding, top_padding)

		self._left_column_width  : int = int(self._width * 0.25 - 5 * 2)
		self._middle_column_width: int = int(self._width * 0.50 - 5 * 2)
		self._right_column_width : int = int(self._width * 0.25 - 5 * 2)
		row                      : int = 0

		self._content_frame.columnconfigure(0, weight=1)
		self._content_frame.columnconfigure(1, weight=2)
		self._content_frame.columnconfigure(2, weight=1)

		# Monitoring
		# 
		self._monitoring_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Monitoring', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._monitoring_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._monitoring_label, f'Monitoring related dashboard settings group.', f'#ffffff', f'#333333')
		row += 1

		poll_rate_descriptor: core.SettingDescriptor = core.Settings.settings_descriptors[core.SettingType.poll_rate_in_ms]
		self._poll_rate_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Poll Rate:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._poll_rate_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._poll_rate_label, f'Poll Rate sets the update tick duration for all processes in the dashboard.', f'#ffffff', f'#333333')

		self._poll_rate_slider: ctkinter.CTkSlider = ctkinter.CTkSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=poll_rate_descriptor.setting_bounds[0],
			to=poll_rate_descriptor.setting_bounds[1],
			number_of_steps=(poll_rate_descriptor.setting_bounds[1] - poll_rate_descriptor.setting_bounds[0]) / 100,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_poll_rate_changed)
		self._poll_rate_slider.grid(row=row, column=1, pady=5, sticky=f'ew')
		self._poll_rate_slider.set(poll_rate_descriptor.setting_default)

		self._poll_rate_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{poll_rate_descriptor.setting_default} ms',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._poll_rate_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		sampling_capacity_descriptor: core.SettingDescriptor = core.Settings.settings_descriptors[core.SettingType.sampling_capacity]
		self._sampling_capacity_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Sampling Cap.:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._sampling_capacity_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._sampling_capacity_label, f'Sampling Capacity sets the capacity for cached widget\'s data.', f'#ffffff', f'#333333')

		self._sampling_capacity_slider: ctkinter.CTkSlider = ctkinter.CTkSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=sampling_capacity_descriptor.setting_bounds[0],
			to=sampling_capacity_descriptor.setting_bounds[1],
			number_of_steps=sampling_capacity_descriptor.setting_bounds[1] - sampling_capacity_descriptor.setting_bounds[0],
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_sampling_capacity_changed)
		self._sampling_capacity_slider.grid(row=row, column=1, pady=5, sticky=f'ew')
		self._sampling_capacity_slider.set(sampling_capacity_descriptor.setting_default)

		self._sampling_capacity_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{sampling_capacity_descriptor.setting_default}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._sampling_capacity_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		self._sampling_capacity_was_changed: bool = False
		row += 1

		self._discard_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._left_column_width, height=25, corner_radius=0,
			text=f'Discard', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', state=f'disabled', command=self._on_discard_button_pressed)
		self._discard_button.grid(row=row, column=0, padx=5, pady=5)
		pages.widgets.Tip(self._discard_button, f'Discard button discards current changes in the setting and returns it\'s value back to the current used value.', f'#ffffff', f'#333333')

		self._save_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Save', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', state=f'disabled', command=self._on_save_button_pressed)
		self._save_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')

		self._default_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._right_column_width, height=25, corner_radius=0,
			text=f'Default', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_default_button_pressed)
		self._default_button.grid(row=row, column=2, padx=5, pady=5)
		pages.widgets.Tip(self._default_button, f'Default button sets the parameter to it\'s default setting value.', f'#ffffff', f'#333333')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Logging
		# 
		self._logging_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Logging', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._logging_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._logging_label, f'Logging related dashboard settings group.', f'#ffffff', f'#333333')
		row += 1

		self._terminal_logging_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Terminal:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._terminal_logging_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		self._terminal_logging_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Enable', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_terminal_logging_button_pressed)
		self._terminal_logging_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		self._terminal_logging_enabled: bool = False

		self._terminal_logging_label_value: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'Disabled',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._terminal_logging_label_value.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._file_logging_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'File:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._file_logging_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		self._file_logging_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Enable', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_file_logging_button_pressed)
		self._file_logging_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		self._file_logging_enabled: bool = False

		self._file_logging_label_value: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'Disabled',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._file_logging_label_value.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._consoles_logging_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Consoles:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._consoles_logging_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		self._consoles_logging_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Enable', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_consoles_logging_button_pressed)
		self._consoles_logging_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		self._consoles_logging_enabled: bool = False

		self._consoles_logging_label_value: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'Disabled',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._consoles_logging_label_value.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

	def _add_separator_line(self, row: int) -> None:
		separator_left: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._left_column_width, height=3, fg_color=f'#333333')
		separator_left.grid(row=row, column=0, sticky=f'ew', padx=(5, 0), pady=5)

		separator_middle: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._middle_column_width, height=3, fg_color=f'#333333')
		separator_middle.grid(row=row, column=1, sticky=f'ew', pady=5)

		separator_right: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._right_column_width, height=3, fg_color=f'#333333')
		separator_right.grid(row=row, column=2, sticky=f'ew', padx=(0, 5), pady=5)

	def update(self) -> None:
		super().update()

	def _update_buttons(self, new_poll_rate_in_ms: int, new_sampling_capacity: int) -> None:
		_, poll_rate_in_ms = self._cvtm.get_setting_value(core.SettingType.poll_rate_in_ms)
		_, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)

		if poll_rate_in_ms != new_poll_rate_in_ms or sampling_capacity != new_sampling_capacity:
			self._discard_button.configure(state=f'normal')
			self._save_button.configure(state=f'normal')
		else:
			self._discard_button.configure(state=f'disabled')
			self._save_button.configure(state=f'disabled')

	def _on_poll_rate_changed(self, value: float) -> None:
		self._poll_rate_value_label.configure(text=f'{int(value)} ms')
		self._update_buttons(int(value), int(self._sampling_capacity_slider.get()))

	def _on_sampling_capacity_changed(self, value: float) -> None:
		self._sampling_capacity_value_label.configure(text=f'{int(value)}')
		self._update_buttons(int(self._sampling_capacity_slider.get()), int(value))
		self._sampling_capacity_was_changed = True

	def _on_discard_button_pressed(self) -> None:
		_, poll_rate_in_ms = self._cvtm.get_setting_value(core.SettingType.poll_rate_in_ms)
		self._poll_rate_slider.set(poll_rate_in_ms)
		self._poll_rate_value_label.configure(text=f'{int(poll_rate_in_ms)} ms')

		_, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
		self._sampling_capacity_slider.set(sampling_capacity)
		self._sampling_capacity_value_label.configure(text=f'{int(sampling_capacity)}')
		self._sampling_capacity_was_changed = False

		self._update_buttons(int(self._poll_rate_slider.get()), int(self._sampling_capacity_slider.get()))

	def _on_save_button_pressed(self) -> None:
		poll_rate_in_ms: int = int(self._poll_rate_slider.get())
		self._cvtm.set_setting_value(core.SettingType.poll_rate_in_ms, poll_rate_in_ms)

		if self._sampling_capacity_was_changed:
			sampling_capacity: int = int(self._sampling_capacity_slider.get())
			self._notifications_factory.show_notification(f'Disconnecting all meters to set the sampling rate to {sampling_capacity}.', pages.NotificationType.Info)
			self._cvtm.remove_all_meters()
			self._cvtm.set_setting_value(core.SettingType.sampling_capacity, sampling_capacity)
			self._sampling_capacity_was_changed = False

		self._update_buttons(int(self._poll_rate_slider.get()), int(self._sampling_capacity_slider.get()))

	def _on_default_button_pressed(self) -> None:
		default_poll_rate_in_ms: int = core.Settings.settings_descriptors[core.SettingType.poll_rate_in_ms].setting_default
		self._poll_rate_slider.set(default_poll_rate_in_ms)
		self._poll_rate_value_label.configure(text=f'{int(default_poll_rate_in_ms)} ms')

		current_sampling_capacity: int = int(self._sampling_capacity_slider.get())
		default_sampling_capacity: int = core.Settings.settings_descriptors[core.SettingType.sampling_capacity].setting_default
		self._sampling_capacity_slider.set(default_sampling_capacity)
		self._sampling_capacity_value_label.configure(text=f'{int(default_sampling_capacity)}')
		self._sampling_capacity_was_changed = current_sampling_capacity != default_sampling_capacity

		self._update_buttons(int(self._poll_rate_slider.get()), int(self._sampling_capacity_slider.get()))

	def _on_terminal_logging_button_pressed(self) -> None:
		self._terminal_logging_enabled = not self._terminal_logging_enabled
		if self._terminal_logging_enabled:
			misc.Loggers.enable_terminal()
			self._terminal_logging_button.configure(text='Disable')
			self._terminal_logging_label_value.configure(text='Enabled')
		else:
			misc.Loggers.disable_terminal()
			self._terminal_logging_button.configure(text='Enable')
			self._terminal_logging_label_value.configure(text='Disabled')

	def _on_file_logging_button_pressed(self) -> None:
		self._file_logging_enabled = not self._file_logging_enabled
		if self._file_logging_enabled:
			misc.Loggers.enable_file()
			self._file_logging_button.configure(text='Disable')
			self._file_logging_label_value.configure(text='Enabled')
		else:
			misc.Loggers.disable_file()
			self._file_logging_button.configure(text='Enable')
			self._file_logging_label_value.configure(text='Disabled')

	def _on_consoles_logging_button_pressed(self) -> None:
		self._consoles_logging_enabled = not self._consoles_logging_enabled
		if self._consoles_logging_enabled:
			misc.Loggers.enable_consoles()
			self._consoles_logging_button.configure(text='Disable')
			self._consoles_logging_label_value.configure(text='Enabled')
		else:
			misc.Loggers.disable_consoles()
			self._consoles_logging_button.configure(text='Enable')
			self._consoles_logging_label_value.configure(text='Disabled')


class MeterSettingsWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, notifications_factory: pages.widgets.NotificationFactory, parent: ctkinter.CTkFrame, width: int, serial_number: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._notifications_factory: pages.NotificationFactory = notifications_factory
		self._serial_number: int = serial_number
		serial_number_str: str = f'{self._serial_number:08X}'
		super().__init__(parent, width, f'{serial_number_str} Settings', bottom_padding, top_padding)

		self._left_column_width  : int = int(self._width * 0.25 - 5 * 2)
		self._middle_column_width: int = int(self._width * 0.50 - 5 * 2)
		self._right_column_width : int = int(self._width * 0.25 - 5 * 2)
		row                      : int = 0

		self._content_frame.columnconfigure(0, weight=1)
		self._content_frame.columnconfigure(1, weight=2)
		self._content_frame.columnconfigure(2, weight=1)

		# Current Sensor
		# 
		self._current_sensor_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Current Sensor', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._current_sensor_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._current_sensor_label, f'Current Sensor related meter settings group.', f'#ffffff', f'#333333')
		row += 1

		self._current_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Current:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._current_label, f'Current related meter settings group.', f'#ffffff', f'#333333')

		self._reset_current_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Reset Current', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_reset_current_button_pressed)
		self._reset_current_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._reset_current_button, f'Reset Current button sends a reset current command to the meter.\nIt should be sent with no current flowing through to correctly calibrate the current sensor with zero current measurement.', f'#ffffff', f'#333333')

		self._current_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Metrics Thresholds
		# 
		self._metrics_thresholds_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
		self._content_frame, width=self._middle_column_width, text=f'Metrics Thresholds', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._metrics_thresholds_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._metrics_thresholds_label, f'Metrics Thresholds related meter settings group.', f'#ffffff', f'#333333')
		row += 1

		self._current_threshold_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Current:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_threshold_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		current_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_thresholds_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=current_descriptor.metric_bounds[0],
			to=current_descriptor.metric_bounds[1],
			number_of_steps=(current_descriptor.metric_bounds[1] - current_descriptor.metric_bounds[0]) * 1000,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_current_threshold_changed)
		self._current_thresholds_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._current_threshold_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{int(current_descriptor.metric_bounds[0]):.{current_descriptor.metric_format}f}, {int(current_descriptor.metric_bounds[1]):.{current_descriptor.metric_format}f} {current_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_threshold_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._voltage_threshold_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Voltage:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_threshold_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		voltage_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_thresholds_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=voltage_descriptor.metric_bounds[0],
			to=voltage_descriptor.metric_bounds[1],
			number_of_steps=(voltage_descriptor.metric_bounds[1] - voltage_descriptor.metric_bounds[0]) * 1000,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_voltage_threshold_changed)
		self._voltage_thresholds_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._voltage_threshold_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{int(voltage_descriptor.metric_bounds[0]):.{voltage_descriptor.metric_format}f}, {int(voltage_descriptor.metric_bounds[1]):.{voltage_descriptor.metric_format}f} {voltage_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_threshold_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._temperature_threshold_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Temperature:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_threshold_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		temperature_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_thresholds_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=temperature_descriptor.metric_bounds[0],
			to=temperature_descriptor.metric_bounds[1],
			number_of_steps=(temperature_descriptor.metric_bounds[1] - temperature_descriptor.metric_bounds[0]) * 100,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_temperature_threshold_changed)
		self._temperature_thresholds_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._temperature_threshold_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{int(temperature_descriptor.metric_bounds[0]):.{temperature_descriptor.metric_format}f}, {int(temperature_descriptor.metric_bounds[1]):.{temperature_descriptor.metric_format}f} {temperature_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_threshold_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Miscellaneous
		# 
		self._miscellaneous_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Miscellaneous', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._miscellaneous_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._miscellaneous_label, f'Miscellaneous meter settings group.', f'#ffffff', f'#333333')
		row += 1

		self._color_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Color:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._color_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._color_label, f'Color related meter settings group.', f'#ffffff', f'#333333')

		self._color_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Set Color', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_set_color_button_pressed)
		self._color_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._color_button, f'Set Color button sets a new color forthe selected meter.', f'#ffffff', f'#333333')

		self._default_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._right_column_width, height=25, corner_radius=0,
			text=f'Default', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_default_button_pressed)
		self._default_button.grid(row=row, column=2, padx=5, pady=5)
		pages.widgets.Tip(self._default_button, f'Default button sets the color to the original value generated from the meter\'s serial number.', f'#ffffff', f'#333333')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Control Buttons
		# 
		self._remove_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Remove', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_remove_button_pressed)
		self._remove_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._remove_button, f'Remove button disconnects and removes specified meter.', f'#ffffff', f'#333333')
		row += 1

	def _add_separator_line(self, row: int) -> None:
		separator_left: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._left_column_width, height=3, fg_color=f'#333333')
		separator_left.grid(row=row, column=0, sticky=f'ew', padx=(5, 0), pady=5)

		separator_middle: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._middle_column_width, height=3, fg_color=f'#333333')
		separator_middle.grid(row=row, column=1, sticky=f'ew', pady=5)

		separator_right: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._right_column_width, height=3, fg_color=f'#333333')
		separator_right.grid(row=row, column=2, sticky=f'ew', padx=(0, 5), pady=5)

	def update(self) -> None:
		super().update()

		meters: dict[int, core.Meter] = self._cvtm.get_meters()
		if self._serial_number in meters:
			meter: core.Meter = meters[self._serial_number]

			if self._title_label is not None:
				self._title_label.configure(text_color=meter.get_color_str())

			current_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
			success, current = meter.get_factored_metric_value(core.MetricType.current)
			if not success:
				current = math.nan

			if meter.is_paused():
				current: float = math.nan

			self._current_value_label.configure(text=f'{current:.{current_descriptor.metric_format}f} {current_descriptor.metric_units}', text_color=meter.get_color_str())

			self._current_threshold_value_label.configure(text_color=meter.get_color_str())
			self._voltage_threshold_value_label.configure(text_color=meter.get_color_str())
			self._temperature_threshold_value_label.configure(text_color=meter.get_color_str())

			if not meter.is_paused():
				success, current = meter.get_factored_metric_value(core.MetricType.current)
				if success:
					values: list[float] = self._current_thresholds_slider.get()
					if not (values[0] < current < values[1]):
						current_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
						self._notifications_factory.show_notification(f'{meter.get_serial_number():08X}: Current exceeded range [{values[0]:.{current_descriptor.metric_format}f}; {values[1]:.{current_descriptor.metric_format}f}] with value {current:.{current_descriptor.metric_format}f}.', pages.NotificationType.Warning, color=meter.get_color_str())

				success, voltage = meter.get_factored_metric_value(core.MetricType.voltage)
				if success:
					values: list[float] = self._voltage_thresholds_slider.get()
					if not (values[0] < voltage < values[1]):
						voltage_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
						self._notifications_factory.show_notification(f'{meter.get_serial_number():08X}: Voltage exceeded range [{values[0]:.{voltage_descriptor.metric_format}f}; {values[1]:.{voltage_descriptor.metric_format}f}] with value {voltage:.{voltage_descriptor.metric_format}f}.', pages.NotificationType.Warning, color=meter.get_color_str())

				success, temperature = meter.get_factored_metric_value(core.MetricType.temperature)
				if success:
					values: list[float] = self._temperature_thresholds_slider.get()
					if not (values[0] < temperature < values[1]):
						temperature_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
						self._notifications_factory.show_notification(f'{meter.get_serial_number():08X}: Temperature exceeded range [{values[0]:.{temperature_descriptor.metric_format}f}; {values[1]:.{temperature_descriptor.metric_format}f}] with value {temperature:.{temperature_descriptor.metric_format}f}.', pages.NotificationType.Warning, color=meter.get_color_str())

	def _on_reset_current_button_pressed(self) -> None:
		self._cvtm.reset_current(self._serial_number)

	def _on_current_threshold_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_threshold_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')

	def _on_voltage_threshold_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_threshold_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')

	def _on_temperature_threshold_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_threshold_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')

	def _on_set_color_button_pressed(self) -> None:
		current_color: str | None = self._cvtm.get_color_str(self._serial_number)
		pick_color_widget: pages.AskColor = pages.AskColor(self._color_button, initial_color=f'#FFFFFF' if current_color is None else current_color)
		color: str = pick_color_widget.get()

		if color is not None:
			self._cvtm.set_color(self._serial_number, misc.rgb_string_to_bytearray(color))

	def _on_default_button_pressed(self) -> None:
		self._cvtm.generate_color_from_serial_number(self._serial_number)

	def _on_remove_button_pressed(self) -> None:
		self._cvtm.remove_meter(self._serial_number)


class MetersSettingsWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, notifications_factory: pages.widgets.NotificationFactory, parent: ctkinter.CTkFrame, width: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._notifications_factory: pages.NotificationFactory = notifications_factory
		super().__init__(parent, width, None, bottom_padding, top_padding, f'#333333')
		self._meters_settings: dict[int, MeterSettingsWidget] = {}

	def update(self) -> None:
		super().update()

		meters         : dict[int, core.Meter]         = self._cvtm.get_meters()
		meter_emulators: dict[int, core.MeterEmulator] = self._cvtm.get_meter_emulators()

		# meters
		for serial_number, _ in meters.items():
			if serial_number not in self._meters_settings and serial_number not in meter_emulators:
				self._meters_settings[serial_number] = MeterSettingsWidget(
					self._cvtm, self._notifications_factory, self._content_frame, self._width, serial_number, bottom_padding=pages.GridItemPadding.far
				)

		# meter emulators
		for serial_number, _ in meters.items():
			if serial_number not in self._meters_settings and serial_number in meter_emulators:
				self._meters_settings[serial_number] = MeterSettingsWidget(
					self._cvtm, self._notifications_factory, self._content_frame, self._width, serial_number, bottom_padding=pages.GridItemPadding.far
				)

		meters_settings_keys: list[int] = list(self._meters_settings.keys())
		for serial_number in meters_settings_keys:
			if serial_number not in meters:
				self._meters_settings[serial_number].destroy()
				del self._meters_settings[serial_number]

		for _, meter_settings in self._meters_settings.items():
			meter_settings.update()


class MeterEmulatorControlWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, serial_number: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._serial_number: int = serial_number
		serial_number_str: str = f'{self._serial_number:08X}'
		super().__init__(parent, width, f'{serial_number_str} Emulator Settings', bottom_padding, top_padding)

		self._left_column_width  : int = int(self._width * 0.25 - 5 * 2)
		self._middle_column_width: int = int(self._width * 0.50 - 5 * 2)
		self._right_column_width : int = int(self._width * 0.25 - 5 * 2)
		row                      : int = 0

		self._content_frame.columnconfigure(0, weight=1)
		self._content_frame.columnconfigure(1, weight=2)
		self._content_frame.columnconfigure(2, weight=1)

		# Metrics
		# 
		self._metrics_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Metrics', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._metrics_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._metrics_label, f'Metrics related meter emulator settings group.', f'#ffffff', f'#333333')
		row += 1

		current_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Current:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._current_label, f'Current represents the meter emulator\'s momentary current.', f'#ffffff', f'#333333')

		self._current_slider: ctkinter.CTkSlider = ctkinter.CTkSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=current_descriptor.metric_bounds[0],
			to=current_descriptor.metric_bounds[1],
			number_of_steps=(current_descriptor.metric_bounds[1] - current_descriptor.metric_bounds[0]) * 1000,
			button_color=f'gray50', button_hover_color=f'gray70', command=self._on_current_changed)
		self._current_slider.grid(row=row, column=1, pady=5, sticky=f'ew')
		self._current_slider.set(0)

		self._current_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{0:.{current_descriptor.metric_format}f} {current_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		voltage_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Voltage:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._voltage_label, f'Voltage represents the meter emulator\'s momentary voltage.', f'#ffffff', f'#333333')

		self._voltage_slider: ctkinter.CTkSlider = ctkinter.CTkSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=voltage_descriptor.metric_bounds[0],
			to=voltage_descriptor.metric_bounds[1],
			number_of_steps=(voltage_descriptor.metric_bounds[1] - voltage_descriptor.metric_bounds[0]) * 1000,
			button_color=f'gray50', button_hover_color=f'gray70', command=self._on_voltage_changed)
		self._voltage_slider.grid(row=row, column=1, pady=5, sticky=f'ew')
		self._voltage_slider.set(0)

		self._voltage_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{0:.{voltage_descriptor.metric_format}f} {voltage_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		temperature_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Temperature:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_label.grid(row=row, column=0, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._temperature_label, f'Temperature represents the meter emulator\'s momentary temperature.', f'#ffffff', f'#333333')

		self._temperature_slider: ctkinter.CTkSlider = ctkinter.CTkSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=temperature_descriptor.metric_bounds[0],
			to=temperature_descriptor.metric_bounds[1],
			number_of_steps=(temperature_descriptor.metric_bounds[1] - temperature_descriptor.metric_bounds[0]) * 100,
			button_color=f'gray50', button_hover_color=f'gray70', command=self._on_temperature_changed)
		self._temperature_slider.grid(row=row, column=1, pady=5, sticky=f'ew')
		self._temperature_slider.set(0)

		self._temperature_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'{0:.{temperature_descriptor.metric_format}f} {temperature_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._metrics_reset_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._left_column_width, height=25, corner_radius=0,
			text=f'Reset', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_metrics_reset_button_pressed)
		self._metrics_reset_button.grid(row=row, column=0, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._metrics_reset_button, f'Reset button resets current, voltage, and temperature sliders back to 0.', f'#ffffff', f'#333333')

		self._metrics_random_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._right_column_width, height=25, corner_radius=0,
			text=f'Random', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_metrics_random_button_pressed)
		self._metrics_random_button.grid(row=row, column=2, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._metrics_random_button, f'Random button sets current, voltage, and temperature sliders to random values in their ranges.', f'#ffffff', f'#333333')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Noise
		# 
		self._noise_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._middle_column_width, text=f'Noise', font=(f'Hack Nerd Font Mono', 13, f'bold'), anchor=f'center')
		self._noise_label.grid(row=row, column=1, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._noise_label, f'Noise related meter emulator settings group.', f'#ffffff', f'#333333')
		row += 1

		self._current_noise_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Current:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_noise_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		current_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_noise_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=-5.0,
			to=5.0,
			number_of_steps=10 * 1000,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_current_noise_changed)
		self._current_noise_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._current_noise_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'-5.000, 5.000 {current_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._current_noise_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._voltage_noise_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Voltage:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_noise_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		voltage_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_noise_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=-5.0,
			to=5.0,
			number_of_steps=10 * 1000,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_voltage_noise_changed)
		self._voltage_noise_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._voltage_noise_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'-5.000, 5.000 {voltage_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._voltage_noise_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._temperature_noise_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._left_column_width, text=f'Temperature:', font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_noise_label.grid(row=row, column=0, pady=5, sticky=f'ew')

		temperature_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_noise_slider: pages.CTkRangeSlider = pages.CTkRangeSlider(
			self._content_frame,
			width=self._middle_column_width,
			from_=-5.0,
			to=5.0,
			number_of_steps=10 * 100,
			button_color=f'gray50', button_hover_color=f'gray70',
			command=self._on_temperature_noise_changed)
		self._temperature_noise_slider.grid(row=row, column=1, pady=5, sticky=f'ew')

		self._temperature_noise_value_label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._content_frame, width=self._right_column_width, text=f'-5.00, 5.00 {temperature_descriptor.metric_units}',
			font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._temperature_noise_value_label.grid(row=row, column=2, pady=5, sticky=f'ew')
		row += 1

		self._noise_reset_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._left_column_width, height=25, corner_radius=0,
			text=f'Reset', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_noise_reset_button_pressed)
		self._noise_reset_button.grid(row=row, column=0, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._noise_reset_button, f'Reset button resets current, voltage, and temperature noise sliders back to their default values.', f'#ffffff', f'#333333')

		self._noise_random_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._right_column_width, height=25, corner_radius=0,
			text=f'Random', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_noise_random_button_pressed)
		self._noise_random_button.grid(row=row, column=2, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._noise_random_button, f'Random button sets current, voltage, and temperature noise sliders to random values in their ranges.', f'#ffffff', f'#333333')
		row += 1

		self._add_separator_line(row)
		row += 1

		# Control Buttons
		# 
		self._remove_button: ctkinter.CTkButton = ctkinter.CTkButton(
			self._content_frame, width=self._middle_column_width, height=25, corner_radius=0,
			text=f'Remove', fg_color=f'#333333', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 12),
			hover_color=f'#181818', command=self._on_remove_button_pressed)
		self._remove_button.grid(row=row, column=1, padx=5, pady=5, sticky=f'ew')
		pages.widgets.Tip(self._remove_button, f'Remove button turns off and removes specified emulator process.', f'#ffffff', f'#333333')
		row += 1

	def _add_separator_line(self, row: int) -> None:
		separator_left: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._left_column_width, height=3, fg_color=f'#333333')
		separator_left.grid(row=row, column=0, sticky=f'ew', padx=(5, 0), pady=5)

		separator_middle: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._middle_column_width, height=3, fg_color=f'#333333')
		separator_middle.grid(row=row, column=1, sticky=f'ew', pady=5)

		separator_right: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=self._right_column_width, height=3, fg_color=f'#333333')
		separator_right.grid(row=row, column=2, sticky=f'ew', padx=(0, 5), pady=5)

	def update(self) -> None:
		super().update()

		meter_emulators: dict[int, core.MeterEmulator] = self._cvtm.get_meter_emulators()

		if self._serial_number in meter_emulators:
			meter_emulator: core.MeterEmulator = meter_emulators[self._serial_number]

			if self._title_label is not None:
				self._title_label.configure(text_color=meter_emulator.get_color_str())

			self._current_slider.set    (meter_emulator._current_baseline    )
			self._voltage_slider.set    (meter_emulator._voltage_baseline    )
			self._temperature_slider.set(meter_emulator._temperature_baseline)
			self._on_current_changed    (meter_emulator._current_baseline    )
			self._on_voltage_changed    (meter_emulator._voltage_baseline    )
			self._on_temperature_changed(meter_emulator._temperature_baseline)

			self._current_noise_slider.set    (meter_emulator._current_noise    )
			self._voltage_noise_slider.set    (meter_emulator._voltage_noise    )
			self._temperature_noise_slider.set(meter_emulator._temperature_noise)
			self._on_current_noise_changed    (meter_emulator._current_noise    )
			self._on_voltage_noise_changed    (meter_emulator._voltage_noise    )
			self._on_temperature_noise_changed(meter_emulator._temperature_noise)

			self._current_value_label.configure(text_color=meter_emulator.get_color_str())
			self._voltage_value_label.configure(text_color=meter_emulator.get_color_str())
			self._temperature_value_label.configure(text_color=meter_emulator.get_color_str())

			self._current_noise_value_label.configure(text_color=meter_emulator.get_color_str())
			self._voltage_noise_value_label.configure(text_color=meter_emulator.get_color_str())
			self._temperature_noise_value_label.configure(text_color=meter_emulator.get_color_str())

	def _on_current_changed(self, value: float) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_value_label.configure(text=f'{value:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_current(self._serial_number, value)

	def _on_voltage_changed(self, value: float) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_value_label.configure(text=f'{value:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_voltage(self._serial_number, value)

	def _on_temperature_changed(self, value: float) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_value_label.configure(text=f'{value:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_temperature(self._serial_number, value)

	def _on_current_noise_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.current]
		self._current_noise_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_current_noise(self._serial_number, values)

	def _on_voltage_noise_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.voltage]
		self._voltage_noise_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_voltage_noise(self._serial_number, values)

	def _on_temperature_noise_changed(self, values: list[float]) -> None:
		descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[core.MetricType.temperature]
		self._temperature_noise_value_label.configure(text=f'{values[0]:.{descriptor.metric_format}f}, {values[1]:.{descriptor.metric_format}f} {descriptor.metric_units}')
		self._cvtm.set_meter_emulator_temperature_noise(self._serial_number, values)

	def _on_metrics_reset_button_pressed(self) -> None:
		# self._current_slider.set(0)
		# self._voltage_slider.set(0)
		# self._temperature_slider.set(0)

		self._on_current_changed    (0)
		self._on_voltage_changed    (0)
		self._on_temperature_changed(0)

	def _on_metrics_random_button_pressed(self) -> None:
		self._current_slider.set    (random.uniform(*core.Metrics.metrics_descriptors[core.MetricType.current    ].metric_bounds))
		self._voltage_slider.set    (random.uniform(*core.Metrics.metrics_descriptors[core.MetricType.voltage    ].metric_bounds))
		self._temperature_slider.set(random.uniform(*core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds))

		self._on_current_changed    (self._current_slider.get()    )
		self._on_voltage_changed    (self._voltage_slider.get()    )
		self._on_temperature_changed(self._temperature_slider.get())

	def _on_noise_reset_button_pressed(self) -> None:
		# self._current_noise_slider.set([-5.0, 5.0])
		# self._voltage_noise_slider.set([-5.0, 5.0])
		# self._temperature_noise_slider.set([-5.0, 5.0])

		self._on_current_noise_changed    ([-5.0, 5.0])
		self._on_voltage_noise_changed    ([-5.0, 5.0])
		self._on_temperature_noise_changed([-5.0, 5.0])

	def _on_noise_random_button_pressed(self) -> None:
		# self._current_noise_slider.set    ()
		# self._voltage_noise_slider.set    ()
		# self._temperature_noise_slider.set()

		self._on_current_noise_changed    (sorted([random.uniform(-5.0, 5.0), random.uniform(-5.0, 5.0)]))
		self._on_voltage_noise_changed    (sorted([random.uniform(-5.0, 5.0), random.uniform(-5.0, 5.0)]))
		self._on_temperature_noise_changed(sorted([random.uniform(-5.0, 5.0), random.uniform(-5.0, 5.0)]))

	def _on_remove_button_pressed(self) -> None:
		self._cvtm.remove_meter(self._serial_number)
		self._cvtm.remove_meter_emulator(self._serial_number)


class MeterEmulatorsControlsWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		super().__init__(parent, width, None, bottom_padding, top_padding, f'#333333')
		self._meter_emulators_controls: dict[int, MeterEmulatorControlWidget] = {}

	def update(self) -> None:
		super().update()

		meter_emulators: dict[int, core.MeterEmulator] = self._cvtm.get_meter_emulators()
		for serial_number, _ in meter_emulators.items():
			if serial_number not in self._meter_emulators_controls:
				self._meter_emulators_controls[serial_number] = MeterEmulatorControlWidget(
					self._cvtm, self._content_frame, self._width, serial_number, bottom_padding=pages.GridItemPadding.far
				)

		meter_emulators_controls_keys: list[int] = list(self._meter_emulators_controls.keys())
		for serial_number in meter_emulators_controls_keys:
			if serial_number not in meter_emulators:
				self._meter_emulators_controls[serial_number].destroy()
				del self._meter_emulators_controls[serial_number]

		for _, meter_emulator_control in self._meter_emulators_controls.items():
			meter_emulator_control.update()


class ConfigurePage(pages.Page):
	def __init__(self, cvtm: core.CVTM, notifications_factory: pages.widgets.NotificationFactory, parent: ctkinter.CTkFrame) -> None:
		super().__init__(cvtm, parent)

		self._scrollable_frame: ctkinter.CTkFrame = self._content_frame.get_scrollable_frame()
		self._left_frame      : ctkinter.CTkFrame = self._content_frame.get_left_frame()
		self._right_frame     : ctkinter.CTkFrame = self._content_frame.get_right_frame()

		left_frame_width : int = self._content_frame.get_left_frame_width()
		right_frame_width: int = self._content_frame.get_right_frame_width()

		self._widgets: list[pages.PackItemWidget] = [
			pages.MetricDisplayWidget   (self._cvtm, self._left_frame , left_frame_width , core.MetricType.uptime, bottom_padding=pages.GridItemPadding.far),
			DashboardSettingsWidget     (self._cvtm, notifications_factory, self._left_frame , left_frame_width , bottom_padding=pages.GridItemPadding.far                        ),
			MetersSettingsWidget        (self._cvtm, notifications_factory, self._left_frame , left_frame_width , bottom_padding=pages.GridItemPadding.far                        ),
			pages.MetricDisplayWidget   (self._cvtm, self._right_frame, right_frame_width, core.MetricType.faults, bottom_padding=pages.GridItemPadding.far),
			MeterEmulatorsControlsWidget(self._cvtm, self._right_frame, right_frame_width, bottom_padding=pages.GridItemPadding.far                        ),
		]
		self._update()

	def _update(self) -> None:
		for widget in self._widgets:
			widget.update()

		poll_rate_in_ms_lower_bound = core.Settings.settings_descriptors[core.SettingType.poll_rate_in_ms].setting_bounds[0]
		self._scrollable_frame.after(poll_rate_in_ms_lower_bound, self._update)
