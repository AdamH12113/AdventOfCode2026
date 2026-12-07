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

# Process the input. It's one line containing a list of microwave buttons in square brackets. I'm
# going to parse they into functions just so I can pretend I'm a cool functional programmer. This
# turned out to be more difficult than I thought because Python lambdas don't actually capture local
# variables like one would expect. The workaround is to create extra parameters with default values.
text_buttons = re.findall(r'\[(.+?)\]', input_text)
print(text_buttons)
buttons = []
for text in text_buttons:
	if text == 'bksp':
		buttons.append(lambda n: n // 10)
	elif text == 'oct':
		buttons.append(lambda n: int(oct(n)[2:]))
	elif '*' in text:
		buttons.append(lambda n, text=text: n * int(text[1:]))
	elif '/' in text:
		buttons.append(lambda n, text=text: n // int(text[1:]))
	elif '->' in text:
		# I really want there to be a cool algorithm for doing this numerically, but I don't think
		# there is.
		first, second = text.split('->')
		buttons.append(lambda n, first=first, second=second: int(str(n).replace(first, second)))
	else:
		buttons.append(lambda n, text=text: n*10 + int(text))

# Part 1: What is the sum of every number reachable via at most three button presses? This is
# trivial to brute-force by using a set to keep track of distinct numbers. Note that zero is always
# reachable by pushing no buttons.
reachable_nums = set([0])
for button1 in buttons:
	num_firstpress = button1(0)
	reachable_nums.add(num_firstpress)
	
	for button2 in buttons:
		num_secondpress = button2(num_firstpress)
		reachable_nums.add(num_secondpress)
		
		for button3 in buttons:
			num_thirdpress = button3(num_secondpress)
			reachable_nums.add(num_thirdpress)
print(f"Part 1: The sum of the reachable numbers is: {sum(reachable_nums)}")

# Part 2: What is the sum of every number reachable in any number of button presses? Numbers can't
# be more than four digits, so this is bounded. My usual way of solving this sort of thing is a
# depth-first search with memorization (I refuse to call it "memoization"; that's a stupid name).
# Recursion makes this easy, but my implementation hit Python's 1000-call depth limit. We only need
# to go at most 10,000 calls deep, so it's easiest to change the recursion limit. A nicer (to the
# interpreter) approach would be to use an iterative implementation with a manually-maintained stack
# for the numbers, but I'm a few days behind at this point.
sys.setrecursionlimit(10000)
reachable_nums = set([0])
depth = 0
def try_all_buttons(start_num):
	global depth
	depth += 1
	for button in buttons:
		new_num = button(start_num)
		if new_num > 9999 or new_num in reachable_nums:
			continue

		reachable_nums.add(new_num)
		try_all_buttons(new_num)
	depth -= 1
try_all_buttons(0)
print(f"Part 2: The sum of the reachable numbers is: {sum(reachable_nums)}")
