import re, sys, copy
from dataclasses import dataclass
from Vector import Vector

# Read the input
try:
	day_num = int(re.findall(r'\d+', __file__)[-1])
	filename_base = 'Example' if '--example' in sys.argv else 'Input'
	filename = filename_base + str(day_num) + '.txt'
	with open(filename, 'rt') as f:
		input_text = f.read()[:-1]
except Exception as e:
	print(f"Error reading input: [{e.__class__.__name__}] {e}")
	exit()

# Process the input. It's a list of location names and directions. The directions can be absolute
# 2D coordinates, coordinates relative to another node, or a point halfway between two other nodes.
# We're going to have to work through the dependencies, but before we can do that, we need to make
# the instructions for each node available. Incidentally, today I learned that I should have been
# using string.splitlines() instead of string.split('\n') for the last, uh, decade or so? Oops.
# Anyway, let's use a dataclass to package the information for convenience.
@dataclass
class Instruction:
	inst_type: str
	coords: Vector | None
	first_ref: str | None
	second_ref: str | None

instructions = dict()
for line in input_text.splitlines():
	# The first word is always the name and the second is always "is".
	words = line.split()
	name = words[0]
	if name in instructions:
		print(f"{name} is present twice!")
		continue
	if words[2] == 'at':
		coords = words[3].split(',')
		instructions[name] = Instruction('at', Vector(int(coords[0]), int(coords[1])), None, None)
	elif words[3] == 'from':
		coords = words[2].split(',')
		instructions[name] = Instruction('from', Vector(int(coords[0]), int(coords[1])), words[4], None)
	else:
		instructions[name] = Instruction('between', None, words[3], words[5])

# Part 1: Using the instructions, find the SHOVEL. We just need to follow the dependencies down
# until we get to the "at" instructions. I find that recursion makes this sort of thing easier to
# implement correctly on the first try, although the use of a mutable dictionary cache means I'm
# not doing true (pure) functional programming.
locations = dict()
def get_location(name):
	if name in locations:
		return locations[name]
	
	inst = instructions[name]
	if inst.inst_type == 'at':
		location = inst.coords
	elif inst.inst_type == 'from':
		location = inst.coords + get_location(inst.first_ref)
	else:
		location = (get_location(inst.first_ref) + get_location(inst.second_ref)) // 2
	locations[name] = location
	return location

answer = get_location('SHOVEL')
print(f"Part 1: The SHOVEL is at: {answer.x},{answer.y}")

# Part 2: What are the coordinates of the X? There are no changes needed from part 1.
#
# ...right?
#
# ...Oh, you BASTARD. You got me good.
#
# I meant to check this before, but in the actual input, locations can appear multiple times. And
# one such location is "JH is between DTCGGQ and X". "X" doesn't appear anywhere else. So the
# dependency graph is not only branching but bidirectional. I think that breaks everything I just
# did.
#
# Classic Advent of Code! Gotta love it!

