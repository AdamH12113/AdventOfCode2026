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

# Process the input. The entire program is a single string on one line. But I have a hunch part 2
# is going to be something like "one million concatenated copies of the program", so let's get a
# head start by converting the letters into numbers so we can do modular arithmetic.
lookup_table = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
program = [lookup_table[c] for c in input_text]

# Part 1: Find the distance the robot travels when running the program. Each instruction (character)
# causes the robot to advance forward to the next matching waypoint. So o -> g is a distance of 2,
# b -> o is a distance of 3, and r -> r is a distance of 6. Modular arithmetic makes this easy.
total_distance = 0
position = 0
for waypoint in program:
	distance = (6 + waypoint - position) % 6
	total_distance += distance if distance > 0 else 6
	position = waypoint
print(f"Part 1: The total distance travelled is: {total_distance}")

# Part 2: Rearrange (i.e., sort) the program to find the maximum possible distance the robot could
# travel with the available waypoint colors. Looking at the examples, the answer to this seems to be
# to sort by color in the order r, v, b, g, y, o. Easy enough.
new_program = [0] * program.count(0)
for waypoint in range(5, 0, -1):
	new_program.extend([waypoint] * program.count(waypoint))

# Now we just repeat the procedure from part 1
total_distance = 0
position = 0
for waypoint in new_program:
	distance = (6 + waypoint - position) % 6
	total_distance += distance if distance > 0 else 6
	position = waypoint
print(f"Part 2: The total distance travelled is: {total_distance}")
