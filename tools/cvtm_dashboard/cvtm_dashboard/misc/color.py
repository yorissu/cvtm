
# 
# @file color.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-12-22
# 

def rgb_string_to_bytearray(rgb_str: str) -> bytearray:
	if rgb_str[0] == '#':
		rgb_str: str = rgb_str[1:]

	if len(rgb_str) != 6:
		raise ValueError("Invalid RGB string format. Must be in #RRGGBB format.")

	r: int = int(rgb_str[0:2], 16)
	g: int = int(rgb_str[2:4], 16)
	b: int = int(rgb_str[4:6], 16)
	return bytearray([r, g, b])
