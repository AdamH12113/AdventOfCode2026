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

# Process the input. Each line contains a barcode consisting of the characters r, o, y, g, b, v,
# and ?. I don't think there's much point in processing these; the puzzle is about checking for
# matches further along the string.
barcodes = input_text.split('\n')
max_length = max(len(bc) for bc in barcodes)

# Part 1: Each barcode can be produced with a string of "instructions", a group of characters that,
# when repeated, matches the barcode, with '?' acting as a wildcard. What is the smallest number of
# required instructions needed to reproduce all of the barcodes? My barcodes are a maximum of 8
# characters long, so we can just try all lengths from 1 to 8 and look for possible matches. To get
# a match, we need the barcode to be periodic with a period equal to the instruction length.
total_instructions = 0
for bc in barcodes:
	# Candidate number of instructions
	for length in range(1, len(bc) + 1):
		# The maximum length is just the entire barcode string repeated back
		if length == len(bc):
			total_instructions += len(bc)
			break

		fail = False
		# Offset within the instructions
		for offset in range(length):
			# Starting at the offset, we need to check characters whose distance in the string is a
			# multiple of length. The number of such characters is the distance from the last index
			# to the current offset divided by the instruction length. These characters must either
			# match or be wildcards.
			num_chars_to_check = ((len(bc) - 1) - offset) // length
			match_chars = set(bc[offset + n*length] for n in range(num_chars_to_check + 1))
			if len(match_chars) > 2 or (len(match_chars) == 2 and '?' not in match_chars):
				fail = True
				break
		
		if not fail:
			total_instructions += length
			break
print(f"Part 1: The total number of required instructions is: {total_instructions}")

# Part 2: Concatenate all the barcodes into a single giant barcode. How many instructions does it
# take to reproduce this barcode? Surprisingly, the exact same method as above works here. Guess
# my implementation was pretty efficient after all!
total_instructions = 0
bc = ''.join(barcodes)

# Candidate length
for length in range(1, len(bc)):
	fail = False
	# Offset within the instructions
	for offset in range(length):
		# Starting at the offset, we need to check characters whose distance in the string is a
		# multiple of length. The number of such characters is the distance from the last index
		# to the current offset divided by the instruction length. These characters must either
		# match or be wildcards.
		num_chars_to_check = ((len(bc) - 1) - offset) // length
		match_chars = set(bc[offset + n*length] for n in range(num_chars_to_check + 1))
		if len(match_chars) > 2 or (len(match_chars) == 2 and '?' not in match_chars):
			fail = True
			break
	
	if not fail:
		total_instructions += length
		break
print(f"Part 2: The total number of required instructions is: {total_instructions}")
