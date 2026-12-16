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

# Part 1: What is the ID of the light that is exactly in the middle of the grid? I can see two
# options here. One is to untangle the lights, converting the list of connections into coordinates
# within a grid with an arbitrary choice of rotation and mirroring. Another is to pick a light and
# and do a breadth-first search until we find a corner, then repeat the process for each light until
# we find the one with the longest distance to a corner. That seems slow and ugly, so let's untangle
# the lights. We'll determine two sides first, then fill in one row at a time. The orientation is
# chosen to match the example layout on the web page.
corners = [c for c in connections if len(connections[c]) == 2]
origin = corners[1]
coords = {Vector(0, 0): origin}
coords[Vector(1, 0)] = list(connections[origin])[1]
coords[Vector(0, 1)] = list(connections[origin])[0]

# Find the top row
node = Vector(1, 0)
while True:
	for neighbor in connections[coords[node]]:
		if len(connections[neighbor]) < 4 and neighbor not in coords.values():
			node += Vector(1, 0)
			coords[node] = neighbor
			break
	if coords[node] in corners:
		break

# Find the left column
node = Vector(0, 1)
while True:
	for neighbor in connections[coords[node]]:
		if len(connections[neighbor]) < 4 and neighbor not in coords.values():
			node += Vector(0, 1)
			coords[node] = neighbor
			break
	if coords[node] in corners:
		break

# Now we know the size of the grid
xsize = max(v.x for v in coords.keys()) + 1
ysize = max(v.y for v in coords.keys()) + 1

# Now we can go row by row to fill in the remaining coordinates. For a coordinate whose ID is
# unknown, the ID will come from the intersection of the neighbor lists of two adjacent known lights.
for y in range(1, ysize):
	for x in range(1, xsize):
		intersection = connections[coords[Vector(x-1, y)]].intersection(connections[coords[Vector(x, y-1)]])
		coord_id = [i for i in intersection if i not in coords.values()][0]
		coords[Vector(x, y)] = coord_id
print(f"Part 1: The ID of the light in the middle of the grid is: {coords[Vector(xsize // 2, ysize // 2)]}")

# Part 2: Adjust the position and orientation of the grid based on provided coordinates. What are
# the coordinates of the light with ID 2026? We need to establish position offset, rotation, and
# mirroring. This seems easier to do manually, but maybe I can come up with some kind of transformation
# matrix just so I'm not completely wimping out. Let's reverse the coordinate dictionary first.
lights = {light_id: coord for (coord, light_id) in coords.items()}

# We can't do a matrix because there's a position adjustment too, so it's not a linear transformation.
# But what we can do is try all eight rotation/mirroring choices for the required lights, checking
# with the position adjustment to see if they match. My Vector class takes care of the rotation, and
# I've now updated it to do mirroring as well. I hacked up the code a bit for the example since the
# target ID and required coordinates are different.
for num_rots in range(3+1):
	for mirror in (False, True):
		id1 = lights[1]
		id2 = lights[2]
		id3 = lights[3]
		if '--example' in sys.argv:
			id2026 = lights[7]
		else:
			id2026 = lights[2026]

		for rot in range(num_rots):
			id1 = id1.rotate_cw()
			id2 = id2.rotate_cw()
			id3 = id3.rotate_cw()
			id2026 = id2026.rotate_cw()
		if mirror:
			id1 = id1.mirror()
			id2 = id2.mirror()
			id3 = id3.mirror()
			id2026 = id2026.mirror()

		if '--example' in sys.argv:
			pos_adj = Vector(11, 20) - id1
			if id2 + pos_adj == Vector(10, 22) and id3 + pos_adj == Vector(12, 20):
				print(f"Part 2: The coordinates of light 2026 are: {id2026 + pos_adj}")
				sys.exit()
		else:
			pos_adj = Vector(47, 30) - id1
			if id2 + pos_adj == Vector(29, 59) and id3 + pos_adj == Vector(56, 35):
				# The string conversion stuff just strips off the parenthesis
				print(f"Part 2: The coordinates of light 2026 are: {str(id2026 + pos_adj)[1:-1]}")
				sys.exit()
