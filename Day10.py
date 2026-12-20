import re, sys, copy
from dataclasses import dataclass, field
from collections import deque
from queue import PriorityQueue
from Vector import Vector, up, down, left, right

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

# Process the input. It's multiple groups of multiple mazes given as 2D ASCII maps -- an exciting
# new direction for maze-based Advent of Code puzzles! The mazes in each group have walls between
# them, so in theory they're independent, but I have a feeling part 2 is going to throw a wrench
# into that. Let's make a combined map and collection of robot starting locations and shelters for
# each group ("region").
@dataclass
class Region:
	xsize: int
	ysize: int
	walls: set[Vector]
	starts: list[Vector]
	shelters: list[Vector]
	distances: dict[Vector, int]

regions_text = input_text.split('\n\n')
regions = []
for rtext in regions_text:
	lines = rtext.splitlines()
	height = len(lines)
	width = len(lines[0])
	region = Region(width, height, set(), list(), list(), dict())
	for y in range(0, height):
		for x in range(0, width):
			# Reverse the Y coordinates for convenience
			c = lines[height - 1 - y][x]
			if c == '#':
				region.walls.add(Vector(x, y))
			elif c == '@':
				region.starts.append(Vector(x, y))
			elif c == 'S':
				region.shelters.append(Vector(x, y))
	regions.append(region)

# Part 1: Determine the fewest instructions (steps) needed to move each robot from its starting
# point to a shelter. What is the product of the number of instructions needed for each region? This
# calls for our old friend, the breadth-first search (BFS). See part 2 for comments on cost tracking.
# We'll start from the end and work backwards to determine the distance to the nearest shelter for
# each location.
def find_shortest_path(region, start, end):
	walls = region.walls
	dists = region.distances
	queue = [end]
	dists[end] = 0

	while len(queue) > 0:
		# Each location has four neighboring locations
		loc = queue.pop()
		dist = dists[loc]
		neighbors = [loc + up, loc + down, loc + left, loc + right]
		for neighbor in neighbors:
			if neighbor not in walls and (neighbor not in dists or dist + 1 < dists[neighbor]):
				dists[neighbor] = dist + 1
				if neighbor not in queue:
					queue.insert(0, neighbor)
	
	if start in dists:
		return dists[start]
	print(f"Error finding path to shelter with start {start} and end {end}!")

# I'm going to make an assumption based on my input, which is that the associated robot starting
# points and shelters end up in the same order in the lists after parsing.
product = 1
for region in regions:
	instructions = 0
	for n in range(len(region.starts)):
		instructions += find_shortest_path(region, region.starts[n], region.shelters[n])
	print(instructions)
	product *= instructions
print(f"Part 1: The product of the minimum required instruction counts is: {product}")

# Part 2: Instructions are now broadcast to all robots in a region simultaneously. What is the
# product of the fewest instructions needed to get all robots in each region into their shelters
# at the same time? This is a very similar problem except now we're working with tuples of robot
# coordinates instead of single coordinates.
def move_robots(robots, walls, direction):
	return tuple((r + direction) if (r + direction not in walls) else r for r in robots)

# This takes a while to run, but it only needs to run once. Or so I thought, but my actual input is
# taking forever just to solve the first region. It looks like there are too many combinations of
# robot positions for a simple BFS to be tractable. I'm running out of steam around 25 instructions,
# which is far fewer than what I needed for part 1. I need some way of pruning the search space.
# Maybe I could exclude configurations where every robot is in a strictly worse position than before?
# I'll have to compute the distances to the shelters first, but that's just a simple extension of
# part 1. In fact, I'll modify part 1 to do that.
#
# That helped. Now I'm up to ~35 instructions, which is less than half of what I need. My queue size
# is still growing rapidly. Hey, I just noticed that I was using a list for the queue. Checking
# whether an item is in a list is an O(n) operation. I switched to a set and now I can get through
# the first region! My next region has twelve robots, though, so... probably still not good enough.
# There must be a better way to do this; people on forums can usually get AoC solution times down
# in the millisecond range. A few minutes later, I did get an answer for the second part. A few
# minutes after that, I had the rest of the parts too! Unfortunately, my answer (1376174800) is too
# high. I'll try loosening my strictly worse check to allow instructions that result in the same
# distances from the shelters. That gives me... a higher number for the first region? How is that
# even possible? It's been a *long* time since I've implemented an A* search, but I feel like that's
# what this puzzle wants me to do.
#
# Wait, trying the example again, I'm now getting the wrong numbers. Must've broken something. Oh,
# crud. The set is returning items in the wrong order, since (surprise!) it's not actually a queue.
# Time for a dumb optimization -- add a set that mirrors the list queue just for membership checking.
# This fixes the answers but is too slow on my second region. Casting about for better data structures,
# I decided to try a deque. Then I had to fix my strictly worse check again. I ran through all 32GB
# of RAM without getting an answer for the second region. Clearly I need a more efficient approach.
def find_shortest_broadcast_path(region):
	walls = region.walls
	start = tuple(region.starts)
	queue = deque([start])
	queue_set = set(queue)
	costs = {start: 0}
	max_cost = 0

	while len(queue) > 0:
		locs = queue.pop()
		queue_set.remove(locs)
		loc_dists = tuple(region.distances[r] for r in locs)
		cost = costs[locs]
		neighbors = [move_robots(locs, walls, up), move_robots(locs, walls, down), move_robots(locs, walls, left), move_robots(locs, walls, right)]
		for neighbor in neighbors:
			if all(r in region.shelters for r in neighbor):
				return cost + 1
			
			# Exclude instructions that move every robot farther away from the shelter
			neighbor_dists = tuple(region.distances[r] for r in neighbor)
			strictly_worse = all(ld < nd for (ld, nd) in zip(loc_dists, neighbor_dists))
			
			if not strictly_worse and (neighbor not in costs or cost + 1 < costs[neighbor]):
				costs[neighbor] = cost + 1
				max_cost = max(max_cost, cost + 1)
				if neighbor not in queue_set:
					queue.insert(0, neighbor)
					queue_set.add(neighbor)
				
	print(f"Error finding path to shelter with start {start} and end {end}!")

# Okay, A* search it is. I'm basing this on the tutorial from here:
#
#   https://www.redblobgames.com/pathfinding/a-star/introduction.html
#
# That implementation uses heapq to implement the priority queue, but Python has a built-in one that
# apparently does that for me. The key requirement here is a heuristic function to estimate the
# remaining distance to the goal. I tried using the sum of the shelter distances, but that gives the
# wrong answers. According to the tutorial, the heuristic must not overestimate the distance. I
# tried using the max distance for any robot instead, and that works on the examples! Unfortunately,
# the answer is still too high on my input (968133000). Maybe the min distance? That takes forever
# again. Bringing back the strictly worse check didn't help. I tried letting it run for several
# hours and ended up with the right answer, so I guess it's good enough.
@dataclass(order = True)
class PrioritizedRobotState:
	priority: int
	item: tuple[Vector] = field(compare = False)

def find_shortest_broadcast_path_faster(region):
	walls = region.walls
	start_locs = tuple(region.starts)
	start = PrioritizedRobotState(0, start_locs)
	queue = PriorityQueue()
	queue.put(start)
	queue_set = set([start_locs])
	costs = {start_locs: 0}

	while not queue.empty():
		locs = queue.get().item
		#loc_dists = tuple(region.distances[r] for r in locs)
		queue_set.remove(locs)
		cost = costs[locs]
		
		neighbors = [move_robots(locs, walls, up), move_robots(locs, walls, down), move_robots(locs, walls, left), move_robots(locs, walls, right)]
		for neighbor in neighbors:
			neighbor_cost = cost + 1
			if all(r in region.shelters for r in neighbor):
				return neighbor_cost

			# Exclude instructions that move every robot farther away from the shelter
			#neighbor_dists = tuple(region.distances[r] for r in neighbor)
			#strictly_worse = all(ld < nd for (ld, nd) in zip(loc_dists, neighbor_dists))

			if (neighbor not in costs or neighbor_cost < costs[neighbor]):# and not strictly_worse:
				costs[neighbor] = neighbor_cost
				priority = neighbor_cost + min(region.distances[r] for r in neighbor)
				if neighbor not in queue_set:
					queue.put(PrioritizedRobotState(priority, neighbor))
					queue_set.add(neighbor)
				
	print(f"Error finding path to shelter with start {start} and end {end}!")

product = 1
for region in regions:
	instructions = find_shortest_broadcast_path_faster(region)
	print(instructions)
	product *= instructions
print(f"Part 2: The product of the minimum required instruction counts is: {product}")

