
# 
# @file update.py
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
from PIL import ImageDraw
import PIL as pillow


class MetersUpdateWidget(pages.widgets.PackItemWidget):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame, width: int, bottom_padding: int = pages.widgets.GridItemPadding.none, top_padding: int = pages.widgets.GridItemPadding.none) -> None:
		self._cvtm: core.CVTM = cvtm
		super().__init__(parent, width, f'Meters Update', bottom_padding, top_padding)

		def create_diagonal_striped_image(width, height, stripe_width, color1, color2) -> pillow.Image:
			image: pillow.Image = pillow.Image.new("RGB", (width, height), color1)
			draw: ImageDraw = ImageDraw.Draw(image)
			
			for i in range(-height, width, stripe_width * 2):
				draw.polygon([(i, 0), (i + stripe_width, 0), (i + stripe_width + height, height), (i + height, height)], fill=color2,)
			return image

		striped_image: pillow.Image = create_diagonal_striped_image(self._width - 40, self._width // 2 - 40, 30, f'#2B2B2B', f'#222222')
		ctk_image: ctkinter.CTkImage = ctkinter.CTkImage(striped_image, size=(self._width - 40, self._width // 2 - 40))

		self._label = ctkinter.CTkLabel(
			self._content_frame, width=self._width - 40, height=self._width // 2 - 40, image=ctk_image,
			text="Not Supported Yet...", font=(f'Hack Nerd Font Mono', 16), anchor=f'center')
		self._label.grid(row=0, column=0, padx=20, pady=20, sticky=f'nsew')

	def update(self) -> None:
		super().update()


class UpdatePage(pages.Page):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame) -> None:
		super().__init__(cvtm, parent)

		self._scrollable_frame: ctkinter.CTkFrame = self._content_frame.get_scrollable_frame()
		self._left_frame      : ctkinter.CTkFrame = self._content_frame.get_left_frame()
		self._right_frame     : ctkinter.CTkFrame = self._content_frame.get_right_frame()

		left_frame_width : int = self._content_frame.get_left_frame_width()
		right_frame_width: int = self._content_frame.get_right_frame_width()

		self._widgets: list[pages.PackItemWidget] = [
			pages.MetricDisplayWidget(self._cvtm, self._left_frame , left_frame_width , core.MetricType.uptime, bottom_padding=pages.GridItemPadding.far),
			MetersUpdateWidget       (self._cvtm, self._left_frame , left_frame_width , bottom_padding=pages.GridItemPadding.far),
			pages.MetricDisplayWidget(self._cvtm, self._right_frame, right_frame_width, core.MetricType.faults, bottom_padding=pages.GridItemPadding.far),
			pages.MetricDisplayWidget(self._cvtm, self._right_frame, right_frame_width, core.MetricType.power , bottom_padding=pages.GridItemPadding.near),
			pages.GraphPlotWidget    (self._cvtm, self._right_frame, right_frame_width, core.MetricType.power),
		]

		self._update()
		
	def _update(self) -> None:
		for widget in self._widgets:
			widget.update()

		poll_rate_in_ms_lower_bound = core.Settings.settings_descriptors[core.SettingType.poll_rate_in_ms].setting_bounds[0]
		self._scrollable_frame.after(poll_rate_in_ms_lower_bound, self._update)
