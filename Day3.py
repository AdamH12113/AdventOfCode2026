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

# Process the input. It's a 2D grid showing the locations of trees (#) and empty spaces (.). For
# part 1, there's actually not much to do here, but part 2 is going to get complicated, so let's
# pull in the vector class I've built over the last few AoCs.
tree_map = input_text.split('\n')
grid_size = len(tree_map)
trees = set()
for y in range(grid_size):
	for x in range(grid_size):
		if tree_map[y][x] == '#':
			trees.add(Vector(x, y))

# Part 1: Count the number of times four trees form a grid-aligned square. A simple iterative method
# should work here -- for each tree, look for other trees to the right, then look for trees at
# matching distances downward.
total_squares = 0
for tree in trees:
	max_possible_size = min(grid_size - tree.x, grid_size - tree.y) - 1
	for size in range(1, max_possible_size + 1):
		x2 = tree.x + size
		y2 = tree.y + size
		if Vector(x2, tree.y) in trees and Vector(tree.x, y2) in trees and Vector(x2, y2) in trees:
			total_squares += 1
print(f"Part 1: The total number of grid-aligned squares in the map is: {total_squares}")

# Part 2: Count the number of times for trees form a NON-grid-aligned square. The description is a
# bit vague, but I think any four sides with equal Manhattan distances should count. The only tricky
# part is the filtering. I think the maximum size for a diagonal square should be equal to the grid
# size. If we look at each tree as a potential topmost corner (top-leftmost for a grid-aligned
# square), then that should get us a reasonable number of coordinates to check. The resulting code
# is slow, but it only needs to run once.
total_squares = 0
for tree in trees:
	# For diagonal squares, the distance to the bottom is the limit
	max_possible_size = grid_size - tree.y - 1
	for distance in range(1, max_possible_size + 1):
		# This loop gives all possible pairs of delta-x and delta-y for each total Manhattan distance
		for dx in range(1, distance + 1):
			dy = distance - dx

			# Let's make a vector that points from the top/leftmost tree to a candidate location
			# for a rightmost/top tree. From there, the two remaining candidate tree locations
			# can be obtained by rotating this vector 90 degrees CW (giving the leftmost/bottom
			# tree location) and by adding the rotated vector to the original vector (producing
			# the bottommost/right tree location).
			rightmost_top = tree + Vector(dx, dy)
			if rightmost_top not in trees:
				continue
			leftmost_bottom = tree + Vector(-dy, dx)
			bottommost_right = tree + Vector(dx - dy, dy + dx)
			if rightmost_top in trees and leftmost_bottom in trees and bottommost_right in trees:
				total_squares += 1
print(f"Part 2: The total number of non-grid-aligned squares in the map is: {total_squares}")
