import re, sys, copy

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

# Process the input. It's a 2D grid showing a partial layout of circuit board traces. I don't see
# any benefit in preprocessing this further.
input_grid = [list(line) for line in input_text.splitlines()]
size = len(input_grid)

# Part 1: Reconstruct as many traces as possible based on the constraint that each trace connects
# exactly two adjacent squares. How long will it take to print the board?

def print_grid(grid):
	for y in range(size):
		print(''.join(grid[y]))
	print()

def reconstruct_traces(grid):
	grid_updated = True
	while grid_updated:
		grid_updated = False
		for y in range(size):
			for x in range(size):
				if grid[y][x] != '.':
					continue

				# Values from adjacent locations
				above = grid[y-1][x] if y > 0 else None
				below = grid[y+1][x] if y < size - 1 else None
				left = grid[y][x-1] if x > 0 else None
				right = grid[y][x+1] if x < size - 1 else None
				
				# Are there connections to adjacent locations?
				connection_from_above = above == '|' or above == 'F' or above == '7'
				connection_from_below = below == '|' or below == 'L' or below == 'J'
				connection_from_left = left == '-' or left == 'F' or left == 'L'
				connection_from_right = right == '-' or right == '7' or right == 'J'
				
				# Are connections to adjacent locations impossible?
				no_connection_above = above != '.' and not connection_from_above
				no_connection_below = below != '.' and not connection_from_below
				no_connection_left = left != '.' and not connection_from_left
				no_connection_right = right != '.' and not connection_from_right
				
				# Each trace is guaranteed to have two paths out of the location. So we can determine
				# the trace's type either from the presence of two adjacent connections or the exclusion
				# of two adjacent connections.
				if (connection_from_above and connection_from_below) or (no_connection_left and no_connection_right):
					grid[y][x] = '|'
					grid_updated = True
				elif (connection_from_left and connection_from_right) or (no_connection_above and no_connection_below):
					grid[y][x] = '-'
					grid_updated = True
				elif (connection_from_below and connection_from_right) or (no_connection_left and no_connection_above):
					grid[y][x] = 'F'
					grid_updated = True
				elif (connection_from_left and connection_from_below) or (no_connection_above and no_connection_right):
					grid[y][x] = '7'
					grid_updated = True
				elif (connection_from_above and connection_from_right) or (no_connection_left and no_connection_below):
					grid[y][x] = 'L'
					grid_updated = True
				elif (connection_from_above and connection_from_left) or (no_connection_right and no_connection_below):
					grid[y][x] = 'J'
					grid_updated = True
	return grid

# Now we can compute the print time
grid = reconstruct_traces(copy.deepcopy(input_grid))
print_grid(grid)
base_print_times = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
total_print_time = sum(base_print_times.get(grid[y][x], 0)*(1 + 1000*x + y) for y in range(size) for x in range(size))
print(f"Part 1: The total print time is: {total_print_time}")

# Part 2: The remaining damaged traces must form a single connected circuit. Deduce all of the trace
# types. How long will it take to print the board now? My first instinct is to look for new rules we
# can apply, but I don't think it's even possible to prevent long-range loops from forming through
# short-range rules. Maybe it's a search problem? Looking at the examples and my input, the remaining
# damaged traces seem to be isolated in small pockets. It probably wouldn't take many guesses to fill
# in the entire board.


