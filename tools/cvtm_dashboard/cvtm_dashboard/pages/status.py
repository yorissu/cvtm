
# 
# @file status.py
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


class StatusPage(pages.Page):
	def __init__(self, cvtm: core.CVTM, parent: ctkinter.CTkFrame) -> None:
		super().__init__(cvtm, parent)

		self._scrollable_frame: ctkinter.CTkFrame = self._content_frame.get_scrollable_frame()
		self._left_frame      : ctkinter.CTkFrame = self._content_frame.get_left_frame()
		self._right_frame     : ctkinter.CTkFrame = self._content_frame.get_right_frame()
		self._bottom_frame    : ctkinter.CTkFrame = self._content_frame.get_bottom_frame()

		left_frame_width  : int = self._content_frame.get_left_frame_width()
		right_frame_width : int = self._content_frame.get_right_frame_width()
		bottom_frame_width: int = self._content_frame.get_bottom_frame_width()

		self._widgets: list[pages.PackItemWidget] = [
			pages.MetricDisplayWidget    (self._cvtm, self._left_frame , left_frame_width , core.MetricType.uptime     , bottom_padding=pages.GridItemPadding.far ),
			pages.MetricDisplayWidget    (self._cvtm, self._right_frame, right_frame_width, core.MetricType.faults     , bottom_padding=pages.GridItemPadding.far ),

			pages.MetricDisplayWidget    (self._cvtm, self._left_frame , left_frame_width , core.MetricType.current    , bottom_padding=pages.GridItemPadding.near),
			pages.GraphPlotWidget        (self._cvtm, self._left_frame , left_frame_width , core.MetricType.current    , bottom_padding=pages.GridItemPadding.near),
			pages.MetricsStatisticsWidget(self._cvtm, self._left_frame , left_frame_width , core.MetricType.current    , bottom_padding=pages.GridItemPadding.far ),

			pages.MetricDisplayWidget    (self._cvtm, self._right_frame, right_frame_width, core.MetricType.voltage    , bottom_padding=pages.GridItemPadding.near),
			pages.GraphPlotWidget        (self._cvtm, self._right_frame, right_frame_width, core.MetricType.voltage    , bottom_padding=pages.GridItemPadding.near),
			pages.MetricsStatisticsWidget(self._cvtm, self._right_frame, right_frame_width, core.MetricType.voltage    , bottom_padding=pages.GridItemPadding.far ),

			pages.MetricDisplayWidget    (self._cvtm, self._left_frame , left_frame_width , core.MetricType.temperature, bottom_padding=pages.GridItemPadding.near),
			pages.GraphPlotWidget        (self._cvtm, self._left_frame , left_frame_width , core.MetricType.temperature, bottom_padding=pages.GridItemPadding.near),
			pages.MetricsStatisticsWidget(self._cvtm, self._left_frame , left_frame_width , core.MetricType.temperature, bottom_padding=pages.GridItemPadding.far ),

			pages.MetricDisplayWidget    (self._cvtm, self._right_frame, right_frame_width, core.MetricType.power      , bottom_padding=pages.GridItemPadding.near),
			pages.GraphPlotWidget        (self._cvtm, self._right_frame, right_frame_width, core.MetricType.power      , bottom_padding=pages.GridItemPadding.near),
			pages.MetricsStatisticsWidget(self._cvtm, self._right_frame, right_frame_width, core.MetricType.power      , bottom_padding=pages.GridItemPadding.far ),

			pages.ConsoleWidget(self._bottom_frame, bottom_frame_width, bottom_padding=pages.GridItemPadding.far),
		]

		self._update()

	def _update(self) -> None:
		for widget in self._widgets:
			widget.update()

		poll_rate_in_ms_lower_bound = core.Settings.settings_descriptors[core.SettingType.poll_rate_in_ms].setting_bounds[0]
		self._scrollable_frame.after(poll_rate_in_ms_lower_bound, self._update)
