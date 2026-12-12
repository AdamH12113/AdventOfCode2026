import re, sys, copy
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

# Process the input. It's a list of connections between numbers lights, which form a square grid.
conn_list = input_text.splitlines()
connections = dict()
for line in conn_list:
	sides = line.split('-')
	left = int(sides[0])
	rights = set(int(c) for c in sides[1].split(','))
	if left not in connections:
		connections[left] = rights
	else:
		connections[left] = connections[left].union(rights)
	for right in rights:
		if right not in connections:
			connections[right] = set([left])
		else:
			connections[right].add(left)
print(connections)

# Part 1: What is the ID of the light that is exactly in the middle of the grid? I can see two
# options here. One is to untangle the lights, converting the list of connections into coordinates
# within a grid with an arbitrary choice of rotation and mirroring. Another is to pick a light and
# and do a breadth-first search until we find a corner, then repeat the process for each light until
# we find the one with the longest distance to a corner. That seems slow and ugly, so let's untangle
# the lights. We'll go around the edges first, then fill in one row at a time. The orientation is
# chosen to match the example layout on the web page.
corners = [c for c in connections if len(connections[c]) == 2]
origin = corners[1]
coords = {Vector(0, 0): origin}
coords[Vector(1, 0)] = list(connections[origin])[1]
coords[Vector(0, 1)] = list(connections[origin])[0]

# Find the top row
for neighbors in connections[coords[Vector(

