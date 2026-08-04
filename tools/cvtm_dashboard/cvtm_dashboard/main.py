
# 
# @file main.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-10-17
# 

import misc
import core
import pages

import customtkinter as ctkinter
import matplotlib.pyplot

import platform
import random


if platform.system() == f'Windows':
	from ctypes import windll
	windll.shcore.SetProcessDpiAwareness(1)
else:
	# todo: fix this also in linux!
	assert False, f'fix this also in linux!'


matplotlib.pyplot.rcParams.update({
	# General plot settings
	'figure.facecolor': '#2B2B2B',       # Dark background for the entire figure
	'axes.facecolor': '#2E2E2E',         # Slightly lighter for the plot background
	'axes.edgecolor': '#3E3E3E',         # Border around the plot
	'axes.labelcolor': 'white',          # Label color
	'text.color': 'white',               # General text color

	# Grid settings
	'grid.color': '#444444',             # Soft gray grid color
	'grid.linestyle': '--',
	'grid.linewidth': 0.5,

	# Tick settings
	'xtick.color': '#C0C0C0',            # Tick colors
	'ytick.color': '#C0C0C0',
	'xtick.direction': 'in',
	'ytick.direction': 'in',

	# Line settings
	'lines.linewidth': 1.5,
	'lines.color': '#3498DB',            # Blue line color similar to CustomTkinter blue

	# Font settings
	'font.size': 8,                     # Base font size
	'font.family': 'Hack Nerd Font Mono',

	# Legend settings
	'legend.facecolor': '#3B3B3B',       # Background color for legend
	'legend.edgecolor': '#4B4B4B',       # Border for legend
	'legend.fontsize': 'small',
	'legend.title_fontsize': 'medium',
})


ctkinter.set_appearance_mode(f'dark')


class PagesController:
	def __init__(self) -> None:
		self._buttons_and_pages: list[tuple[ctkinter.CTkButton, pages.Page]] = []
		self._page_index: int = 0

	def add_button_and_page(self, button: ctkinter.CTkButton, page: pages.page.Page) -> None:
		self._buttons_and_pages.append((button, page))

	def toggle_page(self, page_index: int) -> None:
		if page_index >= len(self._buttons_and_pages):
			return
		
		for index, button_and_page in enumerate(self._buttons_and_pages):
			button, page = button_and_page
			if index == page_index:
				button.configure(fg_color=f'#181818')
				page.enable()
			else:
				button.configure(fg_color=f'#2B2B2B')
				page.disable()
		self._page_index = page_index

	def toggle_page_up(self) -> None:
		self._page_index -= 1
		if self._page_index < 0:
			self._page_index = len(self._buttons_and_pages) - 1
		self.toggle_page(self._page_index)

	def toggle_page_down(self) -> None:
		self._page_index += 1
		if self._page_index >= len(self._buttons_and_pages):
			self._page_index = 0
		self.toggle_page(self._page_index)


class Application:
	def __init__(self, cvtm: core.CVTM) -> None:
		self._cvtm: core.CVTM = cvtm
		self._resized: bool = False

		self._root: ctkinter.CTk = ctkinter.CTk()
		self._root.title('CVTM Dashboard')
		self._root.geometry('1280x720')
		self._root.minsize(1280, 720)
		self._root.resizable(False, True)
		self._root.pack_propagate(False)
		self._root.bind('<Configure>', self._on_resized)
		self._root.protocol('WM_DELETE_WINDOW', self._on_exit_button_pressed)

		self._main_panel: ctkinter.CTkFrame = ctkinter.CTkFrame(self._root, corner_radius=0)
		self._main_panel.pack(expand=True, fill=f'both', padx=0, pady=0)
		self._main_panel.pack_propagate(False)

		self._navigation_panel: ctkinter.CTkFrame = ctkinter.CTkFrame(self._main_panel, width=200, corner_radius=0)
		self._navigation_panel.pack(anchor=f'e', side=f'left', expand=False, fill=f'both', padx=0, pady=0)
		self._navigation_panel.pack_propagate(False)

		self._content_panel: ctkinter.CTkFrame = ctkinter.CTkFrame(self._main_panel, corner_radius=0)
		self._content_panel.pack(anchor=f'e', side=f'left', expand=True, fill=f'both', padx=0, pady=0)
		self._content_panel.pack_propagate(False)

		self._notifications_factory: pages.NotificationFactory = pages.NotificationFactory(self._root)

		self._pages_controller: PagesController = PagesController()
		self._pages_controller.add_button_and_page(
			self._create_navigation_icon_button(f'Status', self._on_status_button_pressed, True),
			pages.StatusPage(self._cvtm, self._content_panel)
		)
		self._pages_controller.add_button_and_page(
			self._create_navigation_icon_button(f'Configure', self._on_configure_button_pressed, True),
			pages.ConfigurePage(self._cvtm, self._notifications_factory, self._content_panel)
		)
		self._pages_controller.add_button_and_page(
			self._create_navigation_icon_button(f'Update', self._on_update_button_pressed, True),
			pages.UpdatePage(self._cvtm, self._content_panel)
		)
		self._pages_controller.add_button_and_page(
			self._create_navigation_icon_button(f'Manual', self._on_manual_button_pressed, True),
			pages.ManualPage(self._cvtm, self._content_panel)
		)
		self._emulate_button: ctkinter.CTkButton = self._create_navigation_icon_button(f'Emulate', self._on_emulate_button_pressed, True)
		self._emulate_preset_button: ctkinter.CTkButton = self._create_navigation_icon_button(f'Emulate Preset', self._on_emulate_preset_button_pressed, True)
		_ = self._create_navigation_icon_button(f'Exit', self._on_exit_button_pressed, False)
		self._pages_controller.toggle_page(0)

		self._root.bind(f'<Up>'  , lambda event: self._pages_controller.toggle_page_up()  )
		self._root.bind(f'<w>'   , lambda event: self._pages_controller.toggle_page_up()  )
		self._root.bind(f'<W>'   , lambda event: self._pages_controller.toggle_page_up()  )
		self._root.bind(f'<Down>', lambda event: self._pages_controller.toggle_page_down())
		self._root.bind(f'<s>'   , lambda event: self._pages_controller.toggle_page_down())
		self._root.bind(f'<S>'   , lambda event: self._pages_controller.toggle_page_down())
		self._root.bind(f'<e>'   , lambda event: self._on_emulate_button_pressed()        )
		self._root.bind(f'<E>'   , lambda event: self._on_emulate_preset_button_pressed() )
		self._root.bind(f'<q>'   , lambda event: self._on_exit_button_pressed()           )
		self._root.bind(f'<Q>'   , lambda event: self._on_exit_button_pressed()           )
		self._root.bind(f'<p>'   , lambda event: self._toggle_pause_and_resume()          )
		self._root.bind(f'<P>'   , lambda event: self._toggle_pause_and_resume()          )

		self._handle_resizing()
		self._root.mainloop()

	def _handle_resizing(self) -> None:
		if self._resized:
			self._root.geometry(f'1280x{max(720, self._root.winfo_height())}')
			self._resized = False
		self._root.after(100, self._handle_resizing)

	def _on_resized(self, event) -> None:
		self._resized = True

	def _create_navigation_icon_button(self, text: str, callback, top: bool) -> ctkinter.CTkButton:
		button: ctkinter.CTkButton = ctkinter.CTkButton(master=self._navigation_panel, corner_radius=0,
			text=text, fg_color=f'transparent', font=(f'Hack Nerd Font Mono', 14, f'bold'), hover_color=f'#181818', command=callback)
		button.pack(side=(f'top' if top else f'bottom'), anchor=f'center', ipady=10, pady=(10, 10))
		return button

	def _on_status_button_pressed(self) -> None:
		self._pages_controller.toggle_page(0)

	def _on_configure_button_pressed(self) -> None:
		self._pages_controller.toggle_page(1)

	def _on_update_button_pressed(self) -> None:
		self._pages_controller.toggle_page(2)

	def _on_manual_button_pressed(self) -> None:
		self._pages_controller.toggle_page(3)

	def _on_emulate_button_pressed(self) -> None:
		if self._emulate_button.cget(f'state') == f'normal':
			self._emulate_button.configure(state=f'disabled')
			self._cvtm.add_meter_emulator(core.MeterEmulator())
			self._emulate_button.configure(state=f'normal')

	def _on_emulate_preset_button_pressed(self) -> None:
		if self._emulate_preset_button.cget(f'state') == f'normal':
			self._emulate_preset_button.configure(state=f'disabled')
			meter_emulator: core.MeterEmulator = core.MeterEmulator()
			self._cvtm.add_meter_emulator(meter_emulator)
			self._root.after(3000, lambda: self._prepare_emulator_preset(meter_emulator.get_serial_number()))

	def _prepare_emulator_preset(self, serial_number: int) -> None:
		self._cvtm.set_meter_emulator_current(serial_number, 0.0)
		self._cvtm.set_meter_emulator_current_noise(serial_number, [-0.010, 0.010])
		self._root.after(3000, lambda: self._calibrate_emulator_preset(serial_number))

	def _calibrate_emulator_preset(self, serial_number: int) -> None:
		self._cvtm.reset_current(serial_number)
		self._root.after(3000, lambda: self._add_emulator_preset(serial_number))

	def _add_emulator_preset(self, serial_number: int) -> None:
		self._cvtm.generate_color_from_serial_number(serial_number)

		self._cvtm.set_meter_emulator_current(
			serial_number, random.uniform(
				core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[0] * 0.9,
				core.Metrics.metrics_descriptors[core.MetricType.current].metric_bounds[1] * 0.9
			)
		)
		self._cvtm.set_meter_emulator_current_noise(serial_number, [-0.010, 0.010])

		self._cvtm.set_meter_emulator_voltage(serial_number, random.uniform(
				core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[0] * 0.9,
				core.Metrics.metrics_descriptors[core.MetricType.voltage].metric_bounds[1] * 0.9
			))
		self._cvtm.set_meter_emulator_voltage_noise(serial_number, [-0.010, 0.010])

		self._cvtm.set_meter_emulator_temperature(serial_number, random.uniform(
				core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[0] * 0.9,
				core.Metrics.metrics_descriptors[core.MetricType.temperature].metric_bounds[1] * 0.9
			))
		self._cvtm.set_meter_emulator_temperature_noise(serial_number, [-0.10, 0.10])
		self._emulate_preset_button.configure(state=f'normal')

	def _on_exit_button_pressed(self) -> None:
		misc.Loggers.disable()
		exit(0)

	def _toggle_pause_and_resume(self) -> None:
		if self._cvtm.any_meter_paused():
			self._cvtm.resume_all_meters()
		else:
			self._cvtm.pause_all_meters()


def main() -> int:
	misc.Loggers.info(f'main: starting the program.')
	cvtm: core.CVTM = core.CVTM()
	_ = Application(cvtm)
	misc.Loggers.info(f'main: exiting the program.')
	return 0


if __name__ == f'__main__':
	exit(main())
