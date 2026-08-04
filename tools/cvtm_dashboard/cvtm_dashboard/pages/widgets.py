
# 
# @file widgets.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-12-24
# 

import misc
import core

import customtkinter as ctkinter
import tkinter
import PIL as pillow
import matplotlib
import matplotlib.lines
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import collections
import threading
import datetime
import math
import enum


class GridItemPadding:
	none: int = 0
	near: int = 1
	far : int = 5


class PackItemWidget:
	def __init__(self, parent: ctkinter.CTkFrame, width: int, title: str | None, bottom_padding: int = GridItemPadding.none, top_padding: int = GridItemPadding.none, fg_color: str = f'#2B2B2B', title_color: str = f'lightgray') -> None:
		self._parent: ctkinter.CTkFrame = parent
		self._width: int = width

		self._base_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, width=self._width, fg_color=fg_color)
		self._base_frame.pack(anchor=f'center', side=f'top', expand=False, fill=f'x', pady=(top_padding, bottom_padding))

		if title is not None:
			self._title_frame: ctkinter.CTkFrame | None = ctkinter.CTkFrame(self._base_frame, corner_radius=0, width=self._width, height=5, fg_color=f'transparent')
			self._title_frame.pack(anchor=f'n', side=f'top', expand=False, fill=f'x')

			self._title_label: ctkinter.CTkLabel | None = ctkinter.CTkLabel(master=self._title_frame, text=f'{title}', text_color=title_color, font=(f'Hack Nerd Font Mono', 14, f'bold'))
			self._title_label.pack(anchor=f'center', side=f'left', expand=True, fill=f'x')
		else:
			self._title_frame: ctkinter.CTkFrame | None = None
			self._title_label: ctkinter.CTkLabel | None = None

		self._content_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._base_frame, corner_radius=0, width=self._width, fg_color=f'transparent')
		self._content_frame.pack(anchor=f'n', side=f'top', expand=False, fill=f'both')

	def update(self) -> None:
		pass

	def destroy(self) -> None:
		self._base_frame.pack_forget()


class MetricDisplay:
	def __init__(self, parent: ctkinter.CTkFrame, width: int, height: int, color: str) -> None:
		self._parent: ctkinter.CTkFrame = parent
		self._height: int = height

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, height=self._height, fg_color=f'transparent')
		self._frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._frame, corner_radius=0, fg_color=f'transparent')
		self._value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._value_field: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._value_frame, width=width, text=f'', text_color=color, font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._value_field.pack(side=f'left', anchor=f'w', expand=True, fill=f'x')

	def update(self, color: str, value: float, format: int, units: str) -> None:
		self._value_field.configure(text=f'{value:.{format}f} {units}', text_color=color)

	def destroy(self) -> None:
		self._frame.destroy()


class MetricDisplayWidget(PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, metric_type: int, bottom_padding: int = GridItemPadding.none, top_padding: int = GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._metric_type: int = metric_type
		self._metric_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[self._metric_type]
		title: str = f'{self._metric_descriptor.metric_name.capitalize()}, {self._metric_descriptor.metric_units}'
		super().__init__(parent, width, title, bottom_padding, top_padding)

		self._height: int = 25
		self._item_width: int = 95
		self._displays: dict[int, MetricDisplay] = {}

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, corner_radius=0, fg_color=f'transparent')
		self._frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._left_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._frame, corner_radius=0, fg_color=f'transparent')
		self._left_frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._title_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._left_frame, corner_radius=0, fg_color=f'transparent')
		self._title_frame.pack(side=f'top', expand=True, fill=f'x')
		self._title_label: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._title_frame, width=self._item_width, text=self._metric_descriptor.metric_name.capitalize(), font=(f'Hack Nerd Font Mono', 12), anchor=f'center')
		self._title_label.pack(side=f'left', expand=True, fill=f'x')

		self._right_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._frame, corner_radius=0, height=15, fg_color=f'transparent')
		self._right_frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'both', padx=10)

		self._canvas: tkinter.Canvas = tkinter.Canvas(self._right_frame, height=self._height, bg=f'#2B2B2B', highlightthickness=0)
		self._canvas.pack(side=f'top', fill=f'both', expand=True)
		self._scrollbar: ctkinter.CTkScrollbar = ctkinter.CTkScrollbar(self._right_frame, orientation=f'horizontal', height=15, command=self._canvas.xview)
		self._scrollbar.pack(side=f'bottom', expand=True, fill=f'both')
		self._canvas.configure(xscrollcommand=self._scrollbar.set)
		self._scrollable_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._canvas, corner_radius=0, bg_color=f'transparent')
		self._canvas.create_window((0, 0), window=self._scrollable_frame, anchor=f'nw')
		self._scrollable_frame.bind(f'<Configure>', self._update_scrollbar)

	def _update_scrollbar(self, event) -> None:
		self._canvas.configure(scrollregion=self._canvas.bbox(f'all'))

	def update(self) -> None:
		super().update()
		meters: dict[int, core.Meter] = self._cvtm.get_meters()

		for serial_number in list(self._displays.keys()):
			if serial_number not in meters:
				display: MetricDisplay = self._displays.pop(serial_number)
				display.destroy()

		for serial_number, meter in meters.items():
			if serial_number not in self._displays:
				self._displays[serial_number] = MetricDisplay(
					self._scrollable_frame, self._item_width, self._height, meter.get_color_str()
				)

		if len(meters) > 0:
			for serial_number, meter in meters.items():
				if meter.is_paused():
					mom_value: float = math.nan
				else:
					status, value = meter.get_factored_metric_value(self._metric_type)
					mom_value: float = value if status else math.nan

				display: MetricDisplay = self._displays[serial_number]
				display.update(meter.get_color_str(), mom_value, self._metric_descriptor.metric_format, self._metric_descriptor.metric_units)

		if len(self._displays) <= 4:
			self._scrollbar.configure(button_color=f'#2B2B2B', button_hover_color=f'#2B2B2B')
		else:
			self._scrollbar.configure(button_color=f'gray50', button_hover_color=f'gray70')


class SamplingData:
	def __init__(self, sampling_capacity: int) -> None:
		self._sampling_capacity: int = sampling_capacity
		self._data: collections.deque[float] = collections.deque([math.nan] * self._sampling_capacity, maxlen=self._sampling_capacity)
		self._data_lock: threading.Lock = threading.Lock()

	def get_sampling_capacity(self) -> int:
		return self._sampling_capacity

	def set_sampling_capacity(self, sampling_capacity: int) -> None:
		with self._data_lock:
			self._sampling_capacity = sampling_capacity
			self._data = collections.deque([math.nan] * self._sampling_capacity, maxlen=self._sampling_capacity)

	def get_data(self) -> collections.deque[float]:
		with self._data_lock:
			return self._data.copy()

	def get_filtered_data(self) -> list[float]:
		data: collections.deque[float] = self.get_data()
		filtered_data: list[float] = [value for value in data if value is not math.nan]
		return filtered_data

	def get_sum(self) -> float:
		filtered_data: list[float] = self.get_filtered_data()
		return math.nan if len(filtered_data) <= 0 else sum(filtered_data)

	def get_min(self) -> float:
		filtered_data: list[float] = self.get_filtered_data()
		return math.nan if len(filtered_data) <= 0 else min(filtered_data)

	def get_max(self) -> float:
		filtered_data: list[float] = self.get_filtered_data()
		return math.nan if len(filtered_data) <= 0 else max(filtered_data)

	def get_avg(self) -> float:
		filtered_data: list[float] = self.get_filtered_data()
		return math.nan if len(filtered_data) <= 0 else sum(filtered_data) / len(filtered_data)

	def get_dev(self) -> float:
		average: float = self.get_avg()
		filtered_data: list[float] = self.get_filtered_data()

		if len(filtered_data) <= 0:
			return math.nan

		variance: float = sum((value - average) ** 2 for value in filtered_data) / len(filtered_data)
		return math.sqrt(variance)

	def append_value(self, value: float) -> None:
		with self._data_lock:
			self._data.append(value)


class GraphPlotLine:
	# todo: add type for 'plot'!
	def __init__(self, plot, sampling_capacity: int, color: str) -> None:
		self._plot = plot
		self._color = color
		self._data: SamplingData = SamplingData(sampling_capacity)
		self._line: matplotlib.lines.Line2D = self._plot.plot(self._data.get_data(), color=self._color, linestyle=f'-', linewidth=1.0)[0]

		self._min_value: matplotlib.text.Annotation = plot.annotate(f'', (0, 0), color=color, fontsize=7, ha=f'center', va=f'center')
		self._max_value: matplotlib.text.Annotation = plot.annotate(f'', (0, 0), color=color, fontsize=7, ha=f'center', va=f'center')
		self._mom_value: matplotlib.text.Text = plot.text(sampling_capacity - 1, 0, f'', color=color, fontsize=7, ha=f'left', va=f'center')

	def update(self, sampling_capacity: int, color: str, value: float, format: int, units: str) -> None:
		if self._data.get_sampling_capacity() != sampling_capacity:
			self._data.set_sampling_capacity(sampling_capacity)

		self._line.set_color(color)
		self._min_value.set_color(color)
		self._max_value.set_color(color)
		self._mom_value.set_color(color)

		self._data.append_value(value)
		self._line.set_ydata(self._data.get_data())

		if len(self._data.get_filtered_data()) <= 0:
			self._min_value.set_text(f'')
			self._max_value.set_text(f'')
			self._mom_value.set_text(f'')
		else:
			self._min_value.set_text(f'{self._data.get_min():.{format}f} {units}')
			self._min_value.set_position((self._data.get_data().index(self._data.get_min()), self._data.get_min()))

			self._max_value.set_text(f'{self._data.get_max():.{format}f} {units}')
			self._max_value.set_position((self._data.get_data().index(self._data.get_max()), self._data.get_max()))

			if value is not math.nan:
				self._mom_value.set_text(f'{value:.{format}f} {units}')
				self._mom_value.set_position((len(self._data.get_data()) - 1, value))
			else:
				self._mom_value.set_text(f'')

	def destroy(self) -> None:
		self._line.remove()
		self._min_value.remove()
		self._max_value.remove()
		self._mom_value.remove()


class GraphPlotWidget(PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, metric_type: int, bottom_padding: int = GridItemPadding.none, top_padding: int = GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._metric_type: int = metric_type
		self._metric_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[self._metric_type]
		super().__init__(parent, width, None, bottom_padding, top_padding)

		self._figure: matplotlib.figure.Figure = matplotlib.figure.Figure(figsize=(width / 100, 2.9), dpi=100)
		self._figure.subplots_adjust(left=0.075, right=0.925, top=0.975, bottom=0.075, wspace=0.2, hspace=0.2)
		self._plot: matplotlib.Axes = self._figure.add_subplot(111)

		self._canvas: FigureCanvasTkAgg = FigureCanvasTkAgg(self._figure, master=self._content_frame)
		self._canvas.draw()
		self._canvas.get_tk_widget().pack(anchor=f'n', side=f'top', expand=False, fill=f'both')

		self._lines: dict[int, GraphPlotLine] = {}

		_, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
		self.set_x_limits(0, sampling_capacity)
		self.set_y_limits(self._metric_descriptor.metric_bounds[0], self._metric_descriptor.metric_bounds[1])
		self.enable_grid()

	def set_x_limits(self, min_x: float, max_x: float) -> None:
		self._plot.set_xticks([0, max_x - 1])
		self._plot.set_xlim(min_x, max_x - 1)

	def set_x_labels(self, left_label: str, right_label: str) -> None:
		self._plot.set_xticklabels([left_label, right_label])

	def set_y_limits(self, min_y: float, max_y: float) -> None:
		self._plot.set_ylim(min_y, max_y)

	def enable_grid(self) -> None:
		self._plot.grid(True)

	def disable_grid(self) -> None:
		self._plot.grid(True)

	def update_canvas(self) -> None:
		self._canvas.draw_idle()

	def update(self) -> None:
		super().update()
		_, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
		meters: dict[int, core.Meter] = self._cvtm.get_meters()

		for serial_number in list(self._lines.keys()):
			if serial_number not in meters:
				line: GraphPlotLine = self._lines.pop(serial_number)
				line.destroy()
				self._canvas.draw_idle()

		for serial_number, meter in meters.items():
			if serial_number not in self._lines:
				self._lines[serial_number] = GraphPlotLine(self._plot, sampling_capacity, meter.get_color_str())

		if len(meters) > 0:
			for serial_number, meter in meters.items():
				if meter.is_paused():
					mom_value: float = math.nan
				else:
					status, value = meter.get_factored_metric_value(self._metric_type)
					mom_value: float = value if status else math.nan

				success, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
				if success:
					line: GraphPlotLine = self._lines[serial_number]
					line.update(sampling_capacity, meter.get_color_str(), mom_value, self._metric_descriptor.metric_format, self._metric_descriptor.metric_units)
					self.set_x_limits(0, sampling_capacity)

		current_time: datetime.datetime = datetime.datetime.now()
		self.set_x_labels(f'', current_time.strftime(f'%H:%M:%S'))
		self.update_canvas()
		misc.Loggers.info(f'{self._metric_type} graph plot: finished an update tick ({len(meters)}).')


class MetricStatistics:
	def __init__(self, parent: ctkinter.CTkFrame, width: int, height: int, sampling_capacity: int, color: str) -> None:
		self._parent: ctkinter.CTkFrame = parent
		self._height: int = height
		self._sampling_capacity: int = sampling_capacity
		self._data: SamplingData = SamplingData(self._sampling_capacity)

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, height=self._height, fg_color=f'transparent')
		self._frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._min_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._frame, corner_radius=0, fg_color=f'transparent')
		self._min_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._min_value_field: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._min_value_frame, width=width, text=f'', text_color=color, font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._min_value_field.pack(side=f'left', anchor=f'w', expand=True, fill=f'x')

		self._max_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._frame, corner_radius=1, fg_color=f'transparent')
		self._max_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._max_value_field: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._max_value_frame, width=width, text=f'', text_color=color, font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._max_value_field.pack(side=f'left', anchor=f'w', expand=True, fill=f'x')

		self._avg_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._frame, corner_radius=0, fg_color=f'transparent')
		self._avg_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._avg_value_field: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._avg_value_frame, width=width, text=f'', text_color=color, font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._avg_value_field.pack(side=f'left', anchor=f'w', expand=True, fill=f'x')

		self._dev_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._frame, corner_radius=0, fg_color=f'transparent')
		self._dev_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._dev_value_field: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._dev_value_frame, width=width, text=f'', text_color=color, font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._dev_value_field.pack(side=f'left', anchor=f'w', expand=True, fill=f'x')

	def update(self, sampling_capacity: int, color: str, value: float, format: int, units: str) -> None:
		if self._data.get_sampling_capacity() != sampling_capacity:
			self._data.set_sampling_capacity(sampling_capacity)

		self._data.append_value(value)
		self._min_value_field.configure(text=f'{self._data.get_min():.{format}f} {units}', text_color=color)
		self._max_value_field.configure(text=f'{self._data.get_max():.{format}f} {units}', text_color=color)
		self._avg_value_field.configure(text=f'{self._data.get_avg():.{format}f} {units}', text_color=color)
		self._dev_value_field.configure(text=f'{self._data.get_dev():.{format}f} {units}', text_color=color)

	def destroy(self) -> None:
		self._frame.destroy()


class MetricsStatisticsWidget(PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, metric_type: int, bottom_padding: int = GridItemPadding.none, top_padding: int = GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		self._metric_type: int = metric_type
		self._metric_descriptor: core.MetricDescriptor = core.Metrics.metrics_descriptors[self._metric_type]
		super().__init__(parent, width, None, bottom_padding, top_padding)

		self._height: int = 110
		self._item_width: int = 95
		self._statistics: dict[int, MetricStatistics] = {}

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, corner_radius=0, fg_color=f'transparent')
		self._frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._left_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._frame, corner_radius=0, width=self._item_width, fg_color=f'transparent')
		self._left_frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x')

		self._min_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._left_frame, corner_radius=0, fg_color=f'transparent')
		self._min_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._min_value_title: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._min_value_frame, width=self._item_width, text=f'Min. Value', font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._min_value_title.pack(side=f'left', anchor=f'w')

		self._max_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._left_frame, corner_radius=0, fg_color=f'transparent')
		self._max_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._max_value_title: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._max_value_frame, width=self._item_width, text=f'Max. Value', font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._max_value_title.pack(side=f'left', anchor=f'w')

		self._avg_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._left_frame, corner_radius=0, fg_color=f'transparent')
		self._avg_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._avg_value_title: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._avg_value_frame, width=self._item_width, text=f'Avg. Value', font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._avg_value_title.pack(side=f'left', anchor=f'w')

		self._dev_value_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(master=self._left_frame, corner_radius=0, fg_color=f'transparent')
		self._dev_value_frame.pack(side=f'top', expand=True, fill=f'x')
		self._dev_value_title: ctkinter.CTkLabel = ctkinter.CTkLabel(master=self._dev_value_frame, width=self._item_width, text=f'Dev. Value', font=(f'Hack Nerd Font Mono', 12), anchor=f'e')
		self._dev_value_title.pack(side=f'left', anchor=f'w')
		Tip(self._dev_value_title, f'Dev. Value represents the "standard deviation" value of the metric.', f'#ffffff', f'#333333')

		self._right_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._frame, corner_radius=0, fg_color=f'transparent')
		self._right_frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x', padx=10)

		self._canvas: tkinter.Canvas = tkinter.Canvas(self._right_frame, height=self._height, bg=f'#2B2B2B', highlightthickness=0)
		self._canvas.pack(side=f'top', fill=f'both', expand=True)
		self._scrollbar: ctkinter.CTkScrollbar = ctkinter.CTkScrollbar(self._right_frame, orientation=f'horizontal', height=15, command=self._canvas.xview)
		self._scrollbar.pack(side=f'bottom', fill=f'x')
		self._canvas.configure(xscrollcommand=self._scrollbar.set)
		self._scrollable_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._canvas, corner_radius=0, bg_color=f'transparent')
		self._canvas.create_window((0, 0), window=self._scrollable_frame, anchor=f'nw')
		self._scrollable_frame.bind(f'<Configure>', self._update_scrollbar)

	def _update_scrollbar(self, event) -> None:
		self._canvas.configure(scrollregion=self._canvas.bbox(f'all'))

	def update(self) -> None:
		super().update()
		_, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
		meters: dict[int, core.Meter] = self._cvtm.get_meters()

		for serial_number in list(self._statistics.keys()):
			if serial_number not in meters:
				analytics: MetricStatistics = self._statistics.pop(serial_number)
				analytics.destroy()

		for serial_number, meter in meters.items():
			if serial_number not in self._statistics:
				self._statistics[serial_number] = MetricStatistics(
					self._scrollable_frame, self._item_width, self._height, sampling_capacity, meter.get_color_str()
				)

		if len(meters) > 0:
			for serial_number, meter in meters.items():
				if meter.is_paused():
					mom_value: float = math.nan
				else:
					status, value = meter.get_factored_metric_value(self._metric_type)
					mom_value: float = value if status else math.nan

				success, sampling_capacity = self._cvtm.get_setting_value(core.SettingType.sampling_capacity)
				if success:
					analytics: MetricStatistics = self._statistics[serial_number]
					analytics.update(sampling_capacity, meter.get_color_str(), mom_value, self._metric_descriptor.metric_format, self._metric_descriptor.metric_units)

		if len(self._statistics) <= 4:
			self._scrollbar.configure(button_color=f'#2B2B2B', button_hover_color=f'#2B2B2B')
		else:
			self._scrollbar.configure(button_color=f'gray50', button_hover_color=f'gray70')


class ConsoleWidget(PackItemWidget):
	class ConsoleLogger(misc.Logger):
		def __init__(self, text: ctkinter.CTkTextbox) -> None:
			super().__init__()
			self._text: ctkinter.CTkTextbox = text

		def log(self, message: str) -> None:
			if self.enabled():
				timestamp: str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
				self._text.insert(tkinter.END, f'[{timestamp}] {message}\n')
				self._text.see(tkinter.END)

		def info(self, message: str) -> None:
			self.log(f'info: {message}')

		def warn(self, message: str) -> None:
			self.log(f'warn: {message}')

		def error(self, message: str) -> None:
			self.log(f'error: {message}')
		
	def __init__(self, parent: ctkinter.CTkFrame, width: int, bottom_padding: int = GridItemPadding.none, top_padding: int = GridItemPadding.none) -> None:
		super().__init__(parent, width, 'Console', bottom_padding, top_padding)

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._content_frame, width=width, corner_radius=0, fg_color=f'transparent')
		self._frame.pack(anchor=f'n', side=f'left', expand=True, fill=f'x', padx=10, pady=10)

		self._text: ctkinter.CTkTextbox = ctkinter.CTkTextbox(
			self._frame, corner_radius=0, width=width - 20, height=400, wrap='word', fg_color='#2B2B2B', font=(f'Hack Nerd Font Mono', 10))
		self._text.pack(side='left', expand=False, fill='x')

		misc.Loggers.bind(ConsoleWidget.ConsoleLogger(self._text))


class Tip:
	def __init__(self, widget, text: str, fg_color: str, bg_color: str) -> None:
		self._widget = widget
		self._text: str = text
		self._delay_in_ms: int = 1000
		self._fg_color: str = fg_color
		self._bg_color: str = bg_color

		self._tip_window: tkinter.Toplevel | None = None
		self._after_id: str | None = None

		self._widget.bind(f'<Enter>', lambda event: self._on_enter())
		self._widget.bind(f'<Leave>', lambda event: self._on_leave())

	def _on_enter(self) -> None:
		self._after_id: str | None = self._widget.after(self._delay_in_ms, self._show_tooltip)

	def _on_leave(self) -> None:
		if self._after_id is not None:
			self._widget.after_cancel(self._after_id)
			self._after_id: str | None = None
		self._hide_tooltip()

	def _show_tooltip(self) -> None:
		if self._tip_window is None:
			self._tip_window: tkinter.Toplevel | None = tkinter.Toplevel(self._widget)
			self._tip_window.wm_overrideredirect(True)
			self._tip_window.configure(bg=self._bg_color)

			x, y, _, height = self._widget.bbox(f'insert')
			widget_x: int = self._widget.winfo_rootx() + x
			widget_y: int = self._widget.winfo_rooty() + y + height + 5

			self._tip_window.wm_geometry(f'+{widget_x}+{widget_y}')
			ctkinter.CTkLabel(self._tip_window, text=self._text, fg_color=self._bg_color, text_color=self._fg_color, corner_radius=0, padx=10, font=(f'Hack Nerd Font Mono', 11)).pack()

	def _hide_tooltip(self) -> None:
		if self._tip_window is not None:
			self._tip_window.destroy()
			self._tip_window: tkinter.Toplevel | None = None


class NotificationType(enum.Enum):
	Info    = (f'#00bfff')
	Success = (f'#28a745')
	Warning = (f'#ffc107')
	Error   = (f'#dc3545')

	def __init__(self, line_color: str) -> None:
		self.line_color: str = line_color


class Notification:
	def __init__(self, factory: 'NotificationFactory', parent: ctkinter.CTkFrame, message: str, notification_type: NotificationType = NotificationType.Info, duration_in_ms: int = 5000, color: str | None = None, callback = None) -> None:
		width : int = 330
		height: int = 65

		self._color: str | None = color
		self._duration_in_ms: int = duration_in_ms
		self._callback = callback
		self._factory: 'NotificationFactory' = factory

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(
			master=parent, corner_radius=0, width=width, height=height, fg_color=f'#2B2B2B', bg_color=f'transparent', border_color=f'#333333', border_width=1)
		self._frame.pack_propagate(False)

		self._left_line_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(
			self._frame, corner_radius=0, width=5, height=height, fg_color=f'#2B2B2B' if self._color is None else self._color, bg_color=f'transparent')
		self._left_line_frame.place(relx=0, rely=0.5, anchor=f'w')

		self._label: ctkinter.CTkLabel = ctkinter.CTkLabel(
			self._frame, text=message, anchor=f'w', font=(f'Hack Nerd Font Mono', 12), justify=f'left', wraplength=width - 40)
		self._label.pack(pady=5, padx=(15, 10), expand=True, fill=f'both')

		close_logo_side_size: int = 25
		self._close_logo_data: pillow.PngImagePlugin.PngImageFile = pillow.Image.open(f'./cvtm_dashboard/assets/close_white.png')
		self._close_logo: ctkinter.CTkImage = ctkinter.CTkImage(dark_image=self._close_logo_data, light_image=self._close_logo_data, size=(close_logo_side_size, close_logo_side_size))
		self._close_label: ctkinter.CTkLabel = ctkinter.CTkLabel(self._frame, width=25, height=25, text=f'', image=self._close_logo, fg_color=f'transparent', bg_color=f'transparent')
		self._close_label.bind(f'<Button-1>', lambda event: self._remove_notification())
		self._close_label.place(relx=0.98, rely=0.1, anchor=f'ne')

		self._right_line_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(
			self._frame, corner_radius=0, width=5, height=height, fg_color=notification_type.line_color, bg_color=f'transparent')
		self._right_line_frame.place(relx=1.0, rely=0.5, anchor=f'e')

		self._factory.add_notification(self)
		self._frame.after(self._duration_in_ms, self._remove_notification)

	def _remove_notification(self) -> None:
		self._factory.remove_notification(self)
		self._frame.destroy()

		if self._callback is not None:
			self._callback()


class NotificationFactory:
	def __init__(self, parent: ctkinter.CTkFrame) -> None:
		self._parent: ctkinter.CTkFrame = parent
		self._notifications: list[Notification] = []
		self._notifications_lock: threading.Lock = threading.Lock()

	def show_notification(self, message: str, notification_type: NotificationType = NotificationType.Info, duration_in_ms: int = 5000, color: str | None = None, callback = None) -> None:
		_ = Notification(self, self._parent, message, notification_type=notification_type, duration_in_ms=duration_in_ms, color=color, callback=callback)

	def add_notification(self, notification) -> None:
		with self._notifications_lock:
			self._notifications.append(notification)

		self.update_notification_positions()

	def remove_notification(self, notification) -> None:
		with self._notifications_lock:
			if notification in self._notifications:
				self._notifications.remove(notification)

		self.update_notification_positions()

	def update_notification_positions(self) -> None:
		with self._notifications_lock:
			for index, notification in enumerate(self._notifications):
				y_offset: int = -20 - (index * 70) - 40
				notification._frame.place(relx=1.0, rely=1.0, x=-21, y=y_offset, anchor=f'se')
