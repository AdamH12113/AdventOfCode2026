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

# Process the input. It's a series of instructions that happen to be very close to valid Python code.
program = input_text.splitlines()

# Part 1: Run the program with the accumulator initialized to 2026. The value in the accumulator
# afterwards is the location ID. What is that location ID? I'm going to do something horrible and
# make Python run the program for us. The only thing we need to do is add an else clause to the
# lines with if statements.
modified_code = []
for line in range(len(program)):
	if 'if' in program[line]:
		modified_code.append(program[line] + ' else acc')
	else:
		modified_code.append(program[line])
code = compile('\n'.join(modified_code), '<string>', 'exec')
acc = 2026
exec(code)
print(f"Part 1: The value in the accumulator is: {acc}")

# Part 2: The program actually takes a location ID and returns the item number of the item stored
# there. How many location IDs contain item 2026? Location IDs can be any positive or negative (!!)
# integer, although the example only uses small positive numbers.
valid_ids = []
for loc_id in range(-1000000, 1000000):
	acc = loc_id
	exec(code)
	if acc == 2026:
		valid_ids.append(loc_id)
print(valid_ids)
