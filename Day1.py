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

# Process the input. It's a list of numbers, one per line. Each number is an ID that represents the
# contents of a single crate.
input_lines = input_text.split('\n')
crates = [int(line) for line in input_lines]

# Part 1: Find the three most common IDs in the list and multiply them together. The list is only
# ~2000 items long, so the easiest way to do this is make a count of each ID, then sort the ID list
# using the counts as keys.
id_counts = {}
for crate in crates:
	if crate not in id_counts:
		id_counts[crate] = 1
	else:
		id_counts[crate] += 1
ids_in_order = sorted(id_counts.keys(), key = id_counts.get)
answer = ids_in_order[-3] * ids_in_order[-2] * ids_in_order[-1]
print(f"Part 1: The product of the three most common IDs is: {answer}")

# Part 2: Find the three least common IDs in the list and multiply them together. This is a trivial
# extension of the first part.
answer = ids_in_order[0] * ids_in_order[1] * ids_in_order[2]
print(f"Part 2: The product of the three least common IDs is: {answer}")
