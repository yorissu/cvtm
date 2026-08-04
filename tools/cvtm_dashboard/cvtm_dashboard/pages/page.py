
# 
# @file page.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-10-31
# 

import core
import pages

import customtkinter as ctkinter
import tkinter
import PIL as pillow


class ConnectedMeterWidget:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, width=121, height=27, corner_radius=0, fg_color=f'transparent', bg_color=f'transparent')
		self._frame.pack_propagate(False)

		control_logo_side_size: int = 25
		control_logo_side_padding: int = 0

		close_logo_side_size: int = 25
		close_logo_side_padding: int = 0

		self._play_logo_data: pillow.PngImagePlugin.PngImageFile = pillow.Image.open(f'./cvtm_dashboard/assets/play.png')
		self._play_logo: ctkinter.CTkImage = ctkinter.CTkImage(dark_image=self._play_logo_data, light_image=self._play_logo_data, size=(control_logo_side_size, control_logo_side_size))
		self._pause_logo_data: pillow.PngImagePlugin.PngImageFile = pillow.Image.open(f'./cvtm_dashboard/assets/pause.png')
		self._pause_logo: ctkinter.CTkImage = ctkinter.CTkImage(dark_image=self._pause_logo_data, light_image=self._pause_logo_data, size=(control_logo_side_size, control_logo_side_size))
		self._close_logo_data: pillow.PngImagePlugin.PngImageFile = pillow.Image.open(f'./cvtm_dashboard/assets/close_black.png')
		self._close_logo: ctkinter.CTkImage = ctkinter.CTkImage(dark_image=self._close_logo_data, light_image=self._close_logo_data, size=(close_logo_side_size, close_logo_side_size))

		self._control_label: ctkinter.CTkLabel = ctkinter.CTkLabel(self._frame, width=control_logo_side_size, height=control_logo_side_size, text=f'', image=self._pause_logo, fg_color=f'transparent', bg_color=f'transparent')
		self._control_label.bind(f'<Button-1>', lambda event, serial_number=f'': self._on_control_button_clicked(event, serial_number))
		self._control_label.pack(anchor=f'nw', side=f'left', padx=control_logo_side_padding, pady=control_logo_side_padding)

		self._serial_number_label: ctkinter.CTkLabel = ctkinter.CTkLabel(self._frame, text=f'', text_color=f'black', font=(f'Hack Nerd Font Mono', 12, f'bold'))
		self._serial_number_label.pack(side=f'left', fill=f'both', expand=True)

		self._close_label: ctkinter.CTkLabel = ctkinter.CTkLabel(self._frame, width=close_logo_side_size, height=close_logo_side_size, text=f'', image=self._close_logo, fg_color=f'transparent', bg_color=f'transparent')
		self._close_label.bind(f'<Button-1>', lambda event, serial_number=f'': self._on_close_button_clicked(event, serial_number))
		self._close_label.pack(anchor=f'ne', side=f'left', padx=close_logo_side_padding, pady=close_logo_side_padding)

	def update(self, serial_number: int, index: int, color: str) -> None:
		meters: dict[int, core.Meter] = self._cvtm.get_meters()

		if serial_number not in meters:
			return

		self._frame.configure(fg_color=color, bg_color=color)

		if meters[serial_number].is_paused():
			control_label_logo: ctkinter.CTkImage = self._play_logo
		else:
			control_label_logo: ctkinter.CTkImage = self._pause_logo

		self._control_label.configure(image=control_label_logo, fg_color=f'transparent', bg_color=f'transparent')
		self._control_label.unbind(f'<Button-1>')
		self._control_label.bind(f'<Button-1>', lambda event, serial_number=serial_number: self._on_control_button_clicked(event, serial_number))

		serial_number_str: str = f'{serial_number:08x}'.upper()
		self._serial_number_label.configure(text=serial_number_str, fg_color=f'transparent')

		self._close_label.configure(fg_color=f'transparent', bg_color=f'transparent')
		self._close_label.unbind(f'<Button-1>')
		self._close_label.bind(f'<Button-1>', lambda event, serial_number=serial_number: self._on_close_button_clicked(event, serial_number))

		self._frame.grid(row=0, column=index, padx=5, pady=5, sticky=f'w')

	def destroy(self) -> None:
		self._frame.grid_forget()

	def _on_control_button_clicked(self, event, serial_number: int) -> None:
		if self._cvtm.is_meter_paused(serial_number):
			self._cvtm.resume_meter(serial_number)
		else:
			self._cvtm.pause_meter(serial_number)

	def _on_close_button_clicked(self, event, serial_number: int) -> None:
		self._cvtm.remove_meter(serial_number)


class ConnectedMetersWidget:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, row: int, column: int) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent
		self._meters_widgets: list[ConnectedMeterWidget] = []

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, fg_color=f'#2B2B2B')
		self._frame.grid(row=row, column=column, padx=3, pady=3, sticky=f'nsew')

		self._canvas: tkinter.Canvas = tkinter.Canvas(self._frame, width=525, height=30, bg=f'#2B2B2B', highlightthickness=0)
		self._canvas.pack(side=f'top', fill=f'both', expand=True)
		self._scrollbar: ctkinter.CTkScrollbar = ctkinter.CTkScrollbar(self._frame, orientation=f'horizontal', height=15, command=self._canvas.xview)
		self._scrollbar.pack(side=f'bottom', fill=f'x')
		self._canvas.configure(xscrollcommand=self._scrollbar.set)
		self._scrollable_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._canvas, corner_radius=0, bg_color=f'transparent')
		self._canvas.create_window((0, 0), window=self._scrollable_frame, anchor=f'nw')
		self._scrollable_frame.bind(f'<Configure>', lambda event: self._update_scrollbar())

	def _update_scrollbar(self) -> None:
		self._canvas.configure(scrollregion=self._canvas.bbox(f'all'))

	def update(self) -> None:
		meters: dict[int, core.Meter] = self._cvtm.get_meters()
		meters_count: int = len(meters)
		buttons_count: int = len(self._meters_widgets)

		while buttons_count < meters_count:
			self._meters_widgets.append(ConnectedMeterWidget(self._cvtm, self._scrollable_frame))
			buttons_count += 1

		for index, (_, meter) in enumerate(meters.items()):
			meter_label: ConnectedMeterWidget = self._meters_widgets[index]
			meter_label.update(meter.get_serial_number(), index, meter.get_color_str())

		if buttons_count > meters_count:
			for index in range(meters_count, buttons_count):
				self._meters_widgets[index].destroy()
			self._meters_widgets = self._meters_widgets[:meters_count]

		if len(self._meters_widgets) <= 4:
			self._scrollbar.configure(button_color=f'#2B2B2B', button_hover_color=f'#2B2B2B')
		else:
			self._scrollbar.configure(button_color=f'gray50', button_hover_color=f'gray70')


class MetersControlsWidget:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, row: int, column: int) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, fg_color=f'#333333', bg_color=f'transparent')
		self._frame.grid(row=row, column=column, padx=0, pady=3, sticky=f'nsew')

		button_width: int = 156
		button_padding: int = 10

		self._remove_all_button: ctkinter.CTkButton = ctkinter.CTkButton(self._frame, width=button_width, height=35, corner_radius=0,
			text=f'Remove All', fg_color=f'#2B2B2B', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 14, f'bold'), hover_color=f'#181818', command=self._on_remove_all_button_pressed)
		self._remove_all_button.grid(row=0, column=0, padx=button_padding, sticky=f'w')

		self._pause_all_button: ctkinter.CTkButton = ctkinter.CTkButton(self._frame, width=button_width, height=35, corner_radius=0,
			text=f'Pause All', fg_color=f'#2B2B2B', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 14, f'bold'), hover_color=f'#181818', command=self._on_pause_all_button_pressed)
		self._pause_all_button.grid(row=0, column=1, padx=button_padding, sticky=f'w')

		self._resume_all_button: ctkinter.CTkButton = ctkinter.CTkButton(self._frame, width=button_width, height=35, corner_radius=0,
			text=f'Resume All', fg_color=f'#2B2B2B', bg_color=f'transparent', font=(f'Hack Nerd Font Mono', 14, f'bold'), hover_color=f'#181818', command=self._on_resume_all_button_pressed)
		self._resume_all_button.grid(row=0, column=2, padx=button_padding, sticky=f'w')

	def _on_remove_all_button_pressed(self) -> None:
		self._cvtm.remove_all_meters()

	def _on_pause_all_button_pressed(self) -> None:
		self._cvtm.pause_all_meters()

	def _on_resume_all_button_pressed(self) -> None:
		self._cvtm.resume_all_meters()


class ContentFrame:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent

		self._x_padding: int = 3
		y_padding      : int = 3

		self._width: int = width - (self._x_padding * 4)

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(
			parent, corner_radius=0, fg_color=f'transparent', bg_color=f'transparent')
		self._frame.pack(anchor=f'nw', side=f'top', expand=True, fill=f'both', padx=self._x_padding, pady=y_padding)

		self._canvas: tkinter.Canvas = tkinter.Canvas(self._frame, width=width, bg=f'#333333', highlightthickness=0)
		self._canvas.pack(side=f'left', expand=True, fill=f'both')
		self._scrollbar: ctkinter.CTkScrollbar = ctkinter.CTkScrollbar(self._frame, orientation=f'vertical', width=15, command=self._canvas.yview)
		self._scrollbar.pack(side=f'right', fill=f'y')
		self._canvas.configure(yscrollcommand=self._scrollbar.set)
		self._scrollable_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._canvas, corner_radius=0, fg_color=f'transparent', bg_color=f'transparent')
		self._canvas.create_window((0, 0), window=self._scrollable_frame, anchor=f'nw')
		self._scrollable_frame.bind(f'<Configure>', lambda event: self._update_scrollbar())

		self._top_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._scrollable_frame, corner_radius=0, width=self._width, fg_color=f'transparent', bg_color=f'transparent')
		self._top_frame.pack(side=f'top', expand=True, fill=f'both')

		self._left_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._top_frame, corner_radius=0, width=530, fg_color=f'transparent', bg_color=f'transparent')
		self._left_frame.pack(side=f'left', expand=True, fill=f'both', padx=self._x_padding)

		self._right_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._top_frame, corner_radius=0, width=530, fg_color=f'transparent', bg_color=f'transparent')
		self._right_frame.pack(side=f'left', expand=True, fill=f'both', padx=self._x_padding)

		self._bottom_frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._scrollable_frame, corner_radius=0, width=self._width + (2 * self._x_padding), fg_color=f'transparent', bg_color=f'transparent')
		self._bottom_frame.pack(side=f'top', expand=True, fill=f'both', padx=self._x_padding)

	def _update_scrollbar(self) -> None:
		self._canvas.configure(scrollregion=self._canvas.bbox(f'all'))

	def get_scrollable_frame(self) -> ctkinter.CTkFrame:
		return self._scrollable_frame

	def get_left_frame(self) -> ctkinter.CTkFrame:
		return self._left_frame

	def get_left_frame_width(self) -> int:
		return self._width // 2

	def get_right_frame(self) -> ctkinter.CTkFrame:
		return self._right_frame

	def get_right_frame_width(self) -> int:
		return self._width // 2

	def get_bottom_frame(self) -> ctkinter.CTkFrame:
		return self._bottom_frame

	def get_bottom_frame_width(self) -> int:
		return self._width + (2 * self._x_padding)


class ControlFrame:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent
		self._width : int = width
		self._height: int = 50

		x_padding: int = 3
		y_padding: int = 3

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(
			parent, corner_radius=0, width=self._width, height=self._height, fg_color=f'transparent', bg_color=f'transparent')
		self._frame.pack(side=f'bottom', expand=False, fill=f'x', padx=x_padding, pady=y_padding)

		self._meters_controls_widget : MetersControlsWidget  = MetersControlsWidget( self._cvtm, self._frame, 0, 0)
		self._connected_meters_widget: ConnectedMetersWidget = ConnectedMetersWidget(self._cvtm, self._frame, 0, 1)

		self._update()
		
	def _update(self) -> None:
		self._connected_meters_widget.update()
		_, poll_rate_in_ms = self._cvtm.get_setting_value(core.SettingType.poll_rate_in_ms)
		self._frame.after(poll_rate_in_ms, self._update)


class Page:
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame) -> None:
		self._cvtm: core.CVTM = cvtm
		self._parent: ctkinter.CTkFrame = parent
		self._width : int = 1060

		self._frame: ctkinter.CTkFrame = ctkinter.CTkFrame(self._parent, corner_radius=0, fg_color=f'transparent', bg_color=f'transparent')
		self._frame.pack(anchor=f'nw', side=f'top', expand=True, fill=f'both')
		self._frame.pack_propagate(False)

		self._content_frame: ContentFrame = ContentFrame(self._cvtm, self._frame, self._width)
		self._control_frame: ControlFrame = ControlFrame(self._cvtm, self._frame, self._width)

	def enable(self) -> None:
		self._frame.pack(expand=True, fill=f'both')

	def disable(self) -> None:
		self._frame.pack_forget()
