class Transition_EFSM(object):
	def __init__(self, s1, inp, s2, predlist, uplist, reaction=0) -> None:
		self.state1: int | str | Sequence[str] | Sequence[int] = s1 # mytype
		self.state2 = s2
		self.reaction = reaction
		self.input = inp
		self.predicate_list = predlist
		self.up_list = uplist # список функций, каждая из которых будет действовать на соответствующую КП. len(up_list) == len (contextVars)

	def print(self):
		print (f"{self.state1} {self.input} {self.state2} {self.reaction} {self.predicate_list} {self.up_list}")

	def __eq__(self, other):
		if (self.state1 == other.state1 and
		self.state2 == other.state2 and
		self.input == other.input and
		self.predicate_list == other.predicate_list and
		self.up_list == other.up_list):
			return 1
		else:
			return 0

	def get_output(self) -> int:
		return self.reaction

	def get_input(self) -> int:
		return self.input

	def get_state1(self) -> int | tuple:
		return self.state1

	def get_state2(self) -> int | tuple:
		return self.state2
