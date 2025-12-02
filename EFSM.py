
class EFSM(object):
	def __init__(self, contvar_num = 2) -> None:
		self.contextVarsNum: int = int(contvar_num)
		self.initialState: str | Sequence
		self.finalStates: Sequence[Sequence[str | int]] = list()
		self.numberOfStates = 0
		self.numberOfInputs = 0
		self.transitionList: list[Transition_EFSM] = [] # список объектов класса Transition_EFSM
		self.currentState:  str | Sequence # self.initialState 
		self.contextVars : list[int] = [0 for i in range(self.contextVarsNum)] 
		self.contextVars_init_values = tuple([0 for x in range(self.contextVarsNum)])

		self.predicates = [[] for x in range(self.contextVarsNum)]
		self.predicates_func = [[] for x in range(self.contextVarsNum)]
		self.isFSM = 0 # если объект это автомат, то 1. Отличие одно: на переходе есть реакция
		self.numberOfOutputs = 0
		self.completionReaction = -1 # выходная реакция, которая будет использоваться при доопределении EFSM.

	@staticmethod
	def read_efa(efa_file_name: str, isFSM: bool = False) -> "EFSM":
		"""Считывание автомата из текстового файла. 

		Args:
			efa_file_name(str): имя файла в формате ".efa" или ".efsm"
			isFSM(bool): True если в файле находится автомат, False - если в файле находится полуавтомат.

		Returns:
			EFSM: автомат, считанный из файла.

		"""
		import re
		import copy

		def replace_varName(matchobj: re.Match) -> str:
			var = matchobj.group(0)
			return f"{var[0]}[{var[1:]}]"

		efa_file = open(efa_file_name, "r")
		efa_list = list(efa_file)
		efa_file.close()
		info: dict [str, Any] = dict() # mytype
		for line in efa_list[:5]:
			splitted = line.strip().split(' ')
			info[splitted[0]] = int(splitted[1]) if len(splitted) == 2 else [int(x) for x in splitted[1:]] # type: ignore

		numberOfStates = info['states_number']
		numberOfInputs = info['actions_number']
		contextVarsNum: int
		if 'variables_number' in info:
			contextVarsNum = int(info['variables_number'])
		else:	
			contextVarsNum = int(info['variables_num'])

		numberOfOutputs = info['outputs_number'] if isFSM == 1 else 0
		initialState = info['start_state']
		if isFSM == 0:
			if type (info['final_state']) == list:
				finalStates = list(set(info['final_state']))
			else:
				finalStates = list(set([info['final_state']]))
		else:
			finalStates = list()

		efa =  EFSM(contextVarsNum)
		efa.isFSM = isFSM
		efa.numberOfStates = numberOfStates
		efa.numberOfInputs = numberOfInputs
		efa.numberOfOutputs = numberOfOutputs
		efa.contextVarsNum = contextVarsNum
		efa.initialState = initialState
		efa.currentState = efa.initialState
		efa.finalStates = finalStates

		return efa

	def check_transitions_for_consistency(self) -> bool:
		""" Проверяет все переходы на консистентность 

		состояния, входы, выходы, записанные на переходах могут быть числами или строками
		Args:
			self(EFSM).
		
		Returns:
			bool:
				True - если все состояния, входы и выходы на всех переходах имеют одинаковый тип, False - иначе
		"""
		if len(self.transitionList) == 0:
			return True
		type_ = type(self.transitionList[0].input)
		for tr in self.transitionList:
			if type(tr.state1) != type_ \
			or type(tr.state2) != type_ \
			or type(tr.reaction) != type_ \
			or type(tr.input) != type_:
				return False
		return True


	def complete_loop(self) -> None:
		# Доопределяет частичный автомат петлями.

		# изменяет список переходов объекта self, новый объект не создается.
		return None

	def move_EFSM(self, inpt) -> tuple[bool, int | str | None]:
		"""Подает один входной символ на автомат в текущем состоянии и изменяет состояние и значения контекстных переменных

		Returns:
			Tuple[bool, Iterable]:
				bool - True если можно сделать переход из текущего состояния под воздействием символа inpt
				Iterable - реакция автомата
		"""
		for t in self.transitionList:
			if str(self.currentState) == str(t.state1) and str(inpt) == str(t.input):
				can_move = 1
				for i in range(self.contextVarsNum):
					if (not t.predicate_list[i](self.contextVars, i)):
						can_move = 0
						break
				if can_move:
					for i in range(self.contextVarsNum):
						self.contextVars[i] = t.up_list[i](self.contextVars, i)[i]						
					self.currentState = t.state2
					return (True, t.reaction)
		else:
			# print ("Error!!! transition not found")
			return (True, inpt)


	# выдает список состояний, список значений конт переменной, и список реакций, получаемых при подаче последовательности seq на автомат
	def move_seq_EFSM(self, seq):
		states_seq = [self.currentState] #последовательность состояний, посещаемых автоматом
		context_seq = [tuple([x for x in self.contextVars])] #последовательность(тюпль) значений, принимаемых контекстными переменными
		reaction_seq = []
		i = 1
		for inp in seq:
			mv = self.move_EFSM(inp)
			if mv[0] != False:
				states_seq.append(i)
				i+=1
				context_seq.append(tuple([x+1 for x in self.contextVars])) 
				self.contextVars = [x+1 for x in self.contextVars]
				reaction_seq.append(f"react_{mv[1]}")
			else:
				self.reset()
				return (-1, None, None)
		# self.reset()
		return (states_seq, context_seq, reaction_seq)