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

# Process the input. There are three small parameters in a fixed format: a seed, a password start,
# and a password length. Regexes are overkill here, but they're also very concise. Note that the
# password start uses 1-based indexing, so we need to convert to 0-based for Python.
seed = re.findall(r'Seed: (.+)', input_text)[0]
password_start = int(re.findall(r'Password start: (.+)', input_text)[0]) - 1
password_length = int(re.findall(r'Password length: (.+)', input_text)[0])

# Part 1: What is the password? We need to apply a simple algorithm (appending a reversed subset of
# the seed to itself) until the resulting string is long enough to provide a password of the
# specified starting index and length. Again, the 1-based indexing is the tricky part. Writing out
# the first few steps is helpful:
#  N   Python list range
#  1   0:1
#  2   1:3
#  3   2:5
#  4   3:7
#  n   n-1:n+n-1
password = seed
N = 1
while len(password) < password_start + password_length:
	password = password + ''.join(reversed(password[N-1:N+N-1]))
	N += 1
print(f"Part 1: The password is: {password[password_start : password_start + password_length]}")

# Part 2: The actual password start value is the given value plus 100 trillion (100000000000000).
# What is the password now? I don't have a hundred terabytes of RAM, so clearly the algorithm must
# produce some structure that we can exploit. The seed itself is very short. I wonder if we could
# work backwards from the starting number? Maybe figure out how many iterations it would take to
# produce that many characters? The length grows quadratically with the number of steps, but the
# square root of a hundred trillion is still too big.
#
# Maybe there's a repeating pattern. Let's try looking at the offsets for some of the letters. Not
# seeing anything obvious, although this makes me wonder about prime factors. This is a cryptography-
# themed puzzle, after all. For the sample and my input, the prime factors are:
#
#                60 = 2 * 2 * 3 * 5
#   100000000000060 = 2 * 2 * 5 * 17 * 19 * 2447 * 6326063
#              1679 = 23 * 73
#   100000000001679 = 3 * 71 * 2357 * 199186919
#
# Not seeing anything suggestive. I'm not even sure the password repeats. It seems like it could --
# the algorithms is constantly re-reversing parts of the string. Okay, what if I look at the end of
# the string after each step? Looks like there might be some repeating patterns there. Okay, how
# about reverse-engineering this. The example's password is "edebcaac". Let's see if that pops up
# anywhere in the first million characters.
#
# Hey, there we go! The string pops up numerous times between indices 2213 and 32129 (0-based), but
# not afterward. I tried going out to 10 million but still didn't see any more. I tried 100 million
# (which took a while), and found another instance around 43.5 million and another large group
# between 59 million and 100 million. Didn't see anything interesting in the prime factors for any
# of those. I think this is a dead end. I bet working backwards is the right thing to do. How, though?
#
# There should be a formula for the size of the password string based on the number of iterations.
# Wikipedia says this is an arithmetic progression with common difference 1, and the sum of this
# series (in this case) after N terms is given by:
#
#  S_N = N*(1 + N)/2
#
# and indeed this matches the algorithm. I think this will let me work backwards to find a chain of
# characters from the password location to the seed. But it's late and I'm tired so that will have
# to wait until another day.
new_start = password_start + 100000000000000
print(seed, new_start, password_length)

def prime_factors(n):
    i = 2
    factors = []
    while i * i <= n:
        if n % i:
            i += 1
        else:
            n //= i
            factors.append(i)
    if n > 1:
        factors.append(n)
    return factors

def gen_string(seed, length):
	pw = seed
	N = 1
	while len(pw) < length:
		pw = pw + ''.join(reversed(pw[N-1:N+N-1]))
		print(N, len(pw) - 5, N*(1+N)//2)
		N += 1
	return pw

test = gen_string(seed, 1000)
