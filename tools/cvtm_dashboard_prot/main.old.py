
# 
# @file main.py
# 
# @copyright This file is a part of the 'cvtm' project and is distributed, and
# licensed under 'MIT' license.
# 
# @author yorissu
# 
# @date 2024-10-17
# 

import tkinter
from tkinter import ttk, simpledialog, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from collections import deque
import random
import matplotlib
import matplotlib.pyplot


class ConnectionDialog(simpledialog.Dialog):
	def body(self, master) -> None:
		self.title(f'Select Connection Method')
		self.resizable(False, False)

		tkinter.Label(master, text=f'Connection Method:').grid(row=0, column=0, padx=10, pady=5)
		
		self._conn_method: tkinter.StringVar = tkinter.StringVar()
		self._method_combobox: ttk.Combobox = ttk.Combobox(master, textvariable=self._conn_method, state=f'readonly')
		
		self._method_combobox[f'values'] = (f'Serial', f'Bluetooth', f'Wi-Fi', f'CAN')
		self._method_combobox.grid(row=0, column=1, padx=10, pady=5)
		self._method_combobox.current(0)  # Default to 'Serial'
		self._method_combobox.bind(f'<<ComboboxSelected>>', self.update_fields)  # Bind selection event

		self._dynamic_label: tkinter.Label = tkinter.Label(master, text=f'Connection Port:')
		self._dynamic_label.grid(row=1, column=0, padx=10, pady=5)
		
		self._dynamic_entry: tkinter.Entry = tkinter.Entry(master)
		self._dynamic_entry.grid(row=1, column=1, padx=10, pady=5)

		self.update_fields()
		return self._dynamic_entry

	def update_fields(self, *args) -> None:
		method: str = self._conn_method.get()
		self._dynamic_entry.delete(0, tkinter.END)

		if method == f'Serial':
			self._dynamic_label.config(text=f'Connection Port (e.g., COM3):')
			self._dynamic_entry.insert(0, f'COM')
		elif method == f'Wi-Fi':
			self._dynamic_label.config(text=f'IP Address or Domain:')
			self._dynamic_entry.insert(0, f'192.168.0.1')
		elif method == f'Bluetooth':
			self._dynamic_label.config(text=f'Device Address (e.g., XX:XX:XX:XX:XX:XX):')
			self._dynamic_entry.insert(0, f'XX:XX:XX:XX:XX:XX')
		elif method == f'CAN':
			self._dynamic_label.config(text=f'CAN Interface (e.g., can0):')
			self._dynamic_entry.insert(0, f'can0')

	def validate(self):
		entry_value: str = self._dynamic_entry.get()
		if not entry_value:
			messagebox.showerror(f'Input Error', f'Please enter a valid value for {self._conn_method.get()}.')
			return False
		return True

	def apply(self):
		self.connection_method: str = self._conn_method.get()
		self.connection_value: str = self._dynamic_entry.get()


class Tab:
	def __init__(self, button: tkinter.Button, frame: ttk.Frame) -> None:
		self.button: tkinter.Button = button
		self.frame: ttk.Frame = frame


class Application:
	FONT: tuple[str, int] = (f'Calibri', 14)

	def __init__(self) -> None:
		self._root: tkinter.Tk = tkinter.Tk()
		self._root.title("CVTM Dashboard")
		self._root.geometry(f'1920x1080')
		self._root.pack_propagate(False)

		# left panel
		# [
		self._left_panel: ttk.Frame = ttk.Frame(self._root, name=f'left_panel_frame')
		self._left_panel.configure(width=250)
		self._left_panel.pack(anchor=f'e', side=f'left', expand=False, fill=f'y')
		self._left_panel.pack_propagate(False)

		self._status_button: tkinter.Button = tkinter.Button(self._left_panel, name=f'status_button')
		self._status_button.configure(height=3, default=f'normal', state=f'normal', text=f'Status', font=Application.FONT)
		self._status_button.pack(side=f'top', expand=False, fill=f'x')
		self._status_button.configure(command=self._on_status_button_pressed)

		self._configure_button: tkinter.Button = tkinter.Button(self._left_panel, name=f'configure_button')
		self._configure_button.configure(height=3, default=f'normal', state=f'normal', text=f'Configure', font=Application.FONT)
		self._configure_button.pack(side=f'top', expand=False, fill=f'x')
		self._configure_button.configure(command=self._on_configure_button_pressed)

		self._update_button: tkinter.Button = tkinter.Button(self._left_panel, name=f'update_button')
		self._update_button.configure(height=3, default=f'normal', state=f'normal', text=f'Update', font=Application.FONT)
		self._update_button.pack(side=f'top', expand=False, fill=f'x')
		self._update_button.configure(command=self._on_update_button_pressed)

		self._manual_button: tkinter.Button = tkinter.Button(self._left_panel, name=f'manual_button')
		self._manual_button.configure(height=3, default=f'normal', state=f'normal', text=f'Manual', font=Application.FONT)
		self._manual_button.pack(side=f'top', expand=False, fill=f'x')
		self._manual_button.configure(command=self._on_manual_button_pressed)

		self._connect_button: tkinter.Button = tkinter.Button(self._left_panel, name=f'connect_button')
		self._connect_button.configure(width=20, height=1, default=f'normal', state=f'normal', text=f'Connect', font=Application.FONT)
		self._connect_button.pack(padx=10, pady=10, side=f'bottom', expand=False)
		self._connect_button.configure(command=self._on_connect_button_pressed)
		# ]

		# right panel
		# [
		self._right_panel: ttk.Frame = ttk.Frame(self._root, name=f'right_panel_frame')
		self._right_panel.configure()
		self._right_panel.pack(anchor=f'w', side=f'left', expand=False, fill=f'y')
		self._right_panel.pack_propagate(False)

		self._status_frame: ttk.Frame = ttk.Frame(self._root, name=f'status_frame')
		self._status_frame.configure()
		self._status_frame.pack(expand=True, fill=f'both')
		self._status_frame.pack_propagate(False)
		self._setup_status_frame()

		self._configure_frame: ttk.Frame = ttk.Frame(self._root, name=f'configure_frame')
		self._configure_frame.configure()
		self._configure_frame.pack(expand=True, fill=f'both')
		self._configure_frame.pack_propagate(False)
		self._setup_configure_frame()

		self._update_frame: ttk.Frame = ttk.Frame(self._root, name=f'update_frame')
		self._update_frame.configure()
		self._update_frame.pack(expand=True, fill=f'both')
		self._update_frame.pack_propagate(False)
		self._setup_update_frame()

		self._manual_frame: ttk.Frame = ttk.Frame(self._root, name=f'manual_frame')
		self._manual_frame.configure()
		self._manual_frame.pack(expand=True, fill=f'both')
		self._manual_frame.pack_propagate(False)
		self._setup_manual_frame()
		# ]

		self._tabs_map: dict[str, Tab] = {
			f'status'    : Tab(self._status_button   , self._status_frame   ),
			f'configure' : Tab(self._configure_button, self._configure_frame),
			f'update'    : Tab(self._update_button   , self._update_frame   ),
			f'manual'    : Tab(self._manual_button   , self._manual_frame   ),
		}
		self._toggle_tab(f'status')
		self._root.mainloop()

	def _setup_status_frame(self) -> None:
		self._current_data: deque = deque([0] * 80, maxlen=80)
		self._voltage_data: deque = deque([0] * 80, maxlen=80)
		self._temperatur_data: deque = deque([0] * 80, maxlen=80)

		def update_plots():
			current_value: float = (random.random() - 0.5) * 60
			voltage_value: float = (random.random() - 0.5) * 60
			temperatur_value: float = (random.random() - 0.5) * 60

			self._current_data.append(current_value)
			self._voltage_data.append(voltage_value)
			self._temperatur_data.append(temperatur_value)

			self._current_plot.clear()
			self._voltage_plot.clear()
			self._temperature_plot.clear()

			self._current_plot.plot(self._current_data, color=f'green')
			self._voltage_plot.plot(self._voltage_data, color=f'blue')
			self._temperature_plot.plot(self._temperatur_data, color=f'red')

			self._current_plot.set_ylim(-50, 50)
			self._voltage_plot.set_ylim(-50, 50)
			self._temperature_plot.set_ylim(-50, 50)

			self._current_plot.grid(True)
			self._voltage_plot.grid(True)
			self._temperature_plot.grid(True)

			from datetime import datetime, timedelta
			current_time = datetime.now()

			self._current_plot.set_xlim([0, len(self._current_data) - 1])
			self._current_plot.set_xticks([0, len(self._current_data) - 1])
			self._current_plot.set_xticklabels(["", current_time.strftime("%H:%M:%S")])

			self._voltage_plot.set_xlim([0, len(self._voltage_data) - 1])
			self._voltage_plot.set_xticks([0, len(self._voltage_data) - 1])
			self._voltage_plot.set_xticklabels(["", current_time.strftime("%H:%M:%S")])

			self._temperature_plot.set_xlim([0, len(self._temperatur_data) - 1])
			self._temperature_plot.set_xticks([0, len(self._temperatur_data) - 1])
			self._temperature_plot.set_xticklabels(["", current_time.strftime("%H:%M:%S")])

			self._current_canvas.draw()
			self._voltage_canvas.draw()
			self._temperature_canvas.draw()

			self._root.after(250, update_plots)

		current_figure: Figure = Figure(figsize=(8, 5), dpi=100)
		self._current_plot: matplotlib.Axes = current_figure.add_subplot(111)
		self._current_canvas: FigureCanvasTkAgg = FigureCanvasTkAgg(current_figure, master=self._status_frame)
		self._current_canvas.draw()
		self._current_canvas.get_tk_widget().grid(row=0, column=0)

		voltage_figure: Figure = Figure(figsize=(8, 5), dpi=100)
		self._voltage_plot: matplotlib.Axes = voltage_figure.add_subplot(111)
		self._voltage_canvas: FigureCanvasTkAgg = FigureCanvasTkAgg(voltage_figure, master=self._status_frame)
		self._voltage_canvas.draw()
		self._voltage_canvas.get_tk_widget().grid(row=0, column=1)

		temperature_figure: Figure = Figure(figsize=(8, 5), dpi=100)
		self._temperature_plot: matplotlib.Axes = temperature_figure.add_subplot(111)
		self._temperature_canvas: FigureCanvasTkAgg = FigureCanvasTkAgg(temperature_figure, master=self._status_frame)
		self._temperature_canvas.draw()
		self._temperature_canvas.get_tk_widget().grid(row=1, column=0)

		self._console_frame: ttk.Frame = ttk.Frame(self._status_frame, name=f'console_frame')
		self._console_frame.configure()
		self._console_frame.grid(row=1, column=1)

		self.text_widget = tkinter.Text(self._console_frame, wrap='word')
		self.text_widget.pack(side='left', expand=True, fill='both')
		self.scrollbar = tkinter.Scrollbar(self._console_frame, command=self.text_widget.yview)
		self.scrollbar.pack(side='right', fill='y')
		self.text_widget.config(yscrollcommand=self.scrollbar.set)
		self.user_at_bottom = True
		self.text_widget.bind('<MouseWheel>', self.on_mouse_wheel)
		self.text_widget.bind('<Key>', self.on_key_press)

		def simulate_data():
			import string
			random_symbols = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
			self.text_widget.insert(tkinter.END, f"{random_symbols}\n")
			if self.user_at_bottom:
				self.text_widget.see(tkinter.END)
			self._root.after(100, simulate_data)
		simulate_data()

		update_plots()

	def on_mouse_wheel(self, event):
		print(event.delta)
		if event.delta > 0:  # Scrolling down
			self.user_at_bottom = False
		else:  # Scrolling up
			self.user_at_bottom = True

	def on_key_press(self, event):
		self.user_at_bottom = False

	def _setup_configure_frame(self) -> None:
		configure_label: tkinter.Label = tkinter.Label(self._configure_frame, text=f'Configure window is not yet implemented!', font=(f'Arial', 24), name=f'configure_label')
		configure_label.pack(expand=True)

	def _setup_update_frame(self) -> None:
		update_label: tkinter.Label = tkinter.Label(self._update_frame, text=f'Update window is not yet implemented!', font=(f'Arial', 24), name=f'update_label')
		update_label.pack(expand=True)

	def _setup_manual_frame(self) -> None:
		manual_label: tkinter.Label = tkinter.Label(self._manual_frame, text=f'Manual window is not yet implemented!', font=(f'Arial', 24), name=f'manual_label')
		manual_label.pack(expand=True)

	def _toggle_tab(self, tab_name: str) -> None:
		for key, value in self._tabs_map.items():
			if key != tab_name:
				value.button.configure(state=f'normal')
				value.frame.pack_forget()
			else:
				value.button.configure(state=f'disabled')
				value.frame.pack(expand=True, fill=f'both')

	def _on_status_button_pressed(self) -> None:
		self._toggle_tab(f'status')

	def _on_configure_button_pressed(self) -> None:
		self._toggle_tab(f'configure')

	def _on_update_button_pressed(self) -> None:
		self._toggle_tab(f'update')

	def _on_manual_button_pressed(self) -> None:
		self._toggle_tab(f'manual')

	def _on_connect_button_pressed(self) -> None:
		pass


def main() -> int:
	Application()
	return 0



# import matplotlib.pyplot as plt
# from collections import deque
# import random


# def main() -> int:
# 	# MAX NO. OF POINTS TO STORE
# 	que = deque(maxlen = 40)
# 	while True:
# 		# GENERATING THE POINTS - FOR DEMO
# 		perc = random.random()
# 		que.append(perc)
# 		# PLOTTING THE POINTS
# 		plt.plot(que)
# 		# SET Y AXIS RANGE
# 		plt.ylim(-1,4)
# 		# DRAW, PAUSE AND CLEAR
# 		plt.draw()
# 		plt.pause(1 / 60)
# 		plt.clf()


if __name__ == f'__main__':
	exit(main())
