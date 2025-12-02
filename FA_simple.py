import sys

"""
Функция для вывода сообщений об ошибках
"""
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

class FA_simple(object):
	"""
	Класс для общих операций с автоматами.

	"""
	def __init__(self) -> None:
		self.initialState: str | int  | Sequence [str | int] = 0
		self.finalStates: Sequence[str | int] 
		self.numberOfStates: int = 0
		self.numberOfInputs: int = 0 
		self.numberOfOutputs: int = 0 
		self.transitionList: Any = [] 
		self.isFSM: int = 0


	@staticmethod
	def read_FSM(filename):
		"""Считывает автомат из файла в формате "fsm".
		Также, проверяет корректность преамбулы.

		Args:
			filename(str): имя файла с автоматом в формате "fsm".

		Returns:
			FA_simple

		"""
		print ("Start reading FSM from file")
		fsm = FA_simple()
		fsm.isFSM = 1
		fsm_file = open(filename, "r")
		fsm_list = list(fsm_file)
		fsm_file.close()
		info: dict [str, int] = dict()
		for line in fsm_list[:6]:
			splitted = line.strip().split(' ')
			info[splitted[0]] = int(splitted[1]) if len(splitted) == 2 else [int(x) for x in splitted[1:]] # type: ignore


		fsm.numberOfStates = info['s']
		fsm.numberOfInputs = info['i']
		fsm.numberOfOutputs = info['o']
		fsm.initialState = info['n0']

		fsm.finalStates = []
		
		for line in fsm_list[6:]:
			elems = [s.strip() for s in line.split(" ")]
			fsm.transitionList.append(elems)

		inp_num_check = len(fsm.get_actions_list()) # inputs
		out_num_check = len(fsm.get_outputs_list())
		sts_num_check = len(fsm.get_states_list())

		eprint ("Проверка вывода ошибки")

		if inp_num_check != fsm.numberOfInputs \
		or out_num_check != fsm.numberOfOutputs \
		or sts_num_check != fsm.numberOfStates:
			eprint ("Error: fsm file is not consistent")
			return fsm

		print ("Reading FSM from file successful")
		return fsm


	def get_states_list(self) -> list[int | str]: 
		"""Возвращает список всех состояний автомата на основе списка переходов.
		Args:
			self (FA_simple).

		Returns:
			list: все состояни автомата из списка переходов.
		"""
		states = set ()
		for tr in self.transitionList:
			states.add(tr[0])
			states.add(tr[2])
		return list(states)

	def get_actions_list(self) -> list[int | str]:
		"""Возвращает список всех входных символов (действий) (полу)автомата на основе списка переходов.
		Args:
			self (FA_simple).

		Returns:
			list: все входные символы (действия) (полу)автомата из списка переходов.
		"""
		actions = set ()
		for tr in self.transitionList:
			actions.add(tr[1])
		return list(actions)
	
	
	def get_outputs_list(self) -> list[int | str]:
		"""Возвращает список всех выходных символов автомата на основе списка переходов.
		Args:
			self (FA_simple).

		Returns:
			list: все выходные символы автомата из списка переходов.
		"""
		outputs = set ()
		for tr in self.transitionList:
			outputs.add(tr[3])
		return list(outputs)

	def seq_watcher(self, input_seq):
		reaction_seq = []
		triple_seq = []
		current_state = self.initialState
		for inp in input_seq:
			for tr in self.transitionList:
				if str(tr[0]) == str(current_state) and str(tr[1]) == str(inp):
					reaction_seq.append(tr[3])

					triple_seq.append(current_state)
					triple_seq.append(tr[3])
					triple_seq.append(tr[2])

					current_state = tr[2]
					break
			else:
				eprint(f"Error! No such transition: s = {current_state} i = {inp}")
				return None, None
		return triple_seq
	
	def seq_catcher (self, input_seq):
		reaction_seq = []
		states_seq = []
		current_state = self.initialState
		for inp in input_seq:
			for tr in self.transitionList:
				if str(tr[0]) == str(current_state) and str(tr[1]) == str(inp):
					reaction_seq.append(tr[3])
					states_seq.append(current_state)
					
					# doubles.append(current_state)
					# doubles.append(tr[3])
					
					current_state = tr[2]
					break
			else:
				eprint(f"Error! No such transition: s = {current_state} i = {inp}")
				return None, None
		return reaction_seq, states_seq # doubles
	

	def move_seq_FSM(self, input_seq):
		"""Принимает входную последовательность и симулирует автомат.

		Args:
			self (FA_simple).

			input_seq (list[int, str]): последовательность входных символов автомата.
		
		Returns:
			list[int, str]: последовательность реакций.

		"""
		reaction_seq = []
		current_state = self.initialState
		for inp in input_seq:
			for tr in self.transitionList:
				if str(tr[0]) == str(current_state) and str(tr[1]) == str(inp):
					reaction_seq.append(tr[3])
					current_state = tr[2]
					break
			else:
				eprint(f"Error! No such transition: s = {current_state} i = {inp}")
				return None, None
		return reaction_seq, current_state


	def write_FSM(self, filename):
		"""Выводит описание автомата в файл формата "fsm".

		Args:
			self(FA_simple).

			filename (str): Имя файла, куда будет записан автомат.
		"""
		from operator import itemgetter
		states =  sorted(self.get_states_list())
		actions = sorted(self.get_actions_list())
		outputs = sorted(self.get_outputs_list())

		fsmtext = f"F 0\ns {len(states)}\ni {len(actions)}\no {len(outputs)}\nn0 {self.initialState}\np {len(self.transitionList)}\n"
		sortedtranslist = sorted([x for x in self.transitionList], key=itemgetter(0,1,2))
		for tr in sortedtranslist:
			fsmtext += f"{tr[0]} {tr[1]} {tr[2]} {tr[3]}\n"

		with open (filename, "w") as file:
			file.write(fsmtext)


	def complete(self, comptype = 'loop', reaction = -1):
		"""
		Доопределяет частичный автомат либо петлей либо с помощью Don't Care State

		Args:
			comptype (str). Возможные значения: 'loop', 'DCS'.
				'loop' - доопределение петлей с реакцией reaction
				'DCS' - доопределение с помощью перехода в don't care state (DCS) с реакцией reaction
		
			reaction (int): реакция для доопределенных переходов в don't care state.
				-1 - берется любая реакция из выходного алфавита
		
		"""
		from operator import itemgetter

		if comptype == 'DCS':
			DC_state = self.numberOfStates
		elif comptype == 'loop':
			pass
		else:
			eprint (f"Error! Specify completion type: loop or DCS")
			return
		
		if reaction == -1:
			reaction = self.get_outputs_list()[0]

		for s in sorted(self.get_states_list()):
			for i in sorted(self.get_actions_list()):
				for tr in sorted([x for x in self.transitionList], key=itemgetter(0,1,2)):
					if tr[0] == s and tr[1] == i:
						break
				else:
					if comptype == 'DCS':
						self.transitionList.append((s, i, DC_state, reaction))
					else:
						self.transitionList.append((s, i, s, reaction))

		if comptype == 'DCS':
			self.numberOfStates += 1
			for i in range(0, self.numberOfInputs):
				self.transitionList.append((DC_state, i, DC_state, reaction))


	@staticmethod
	def read_FA(filename):
		"""Считывает полуавтомат из файла в формате "fa".

		Args:
			filename(str): имя файла с автоматом в формате "fa".

		Returns:
			FA_simple.

		"""
		fsm = FA_simple()
		fsm.isFSM = 0
		fsm_file = open(filename, "r")
		fsm_list = list(fsm_file)
		fsm_file.close()
		info: dict [str, Any] = dict() # 
		for line in fsm_list[:4]:
			splitted = line.strip().split(' ')
			info[splitted[0]] = int(splitted[1]) if len(splitted) == 2 else [int(x) for x in splitted[1:]]

		fsm.numberOfStates = info['states_number']
		fsm.numberOfInputs = info['actions_number']
		fsm.initialState = info['start_state']
		if fsm.isFSM == 0:
			if type (info['final_state']) == list:
				fsm.finalStates = list(set(info['final_state']))
			else:
				fsm.finalStates = list(set([info['final_state']]))
		else:
			fsm.finalStates = list()

		for line in fsm_list[4:]:
			elems = [s.strip() for s in line.split(" ")]
			fsm.transitionList.append(elems)

		return fsm
		


	def accept_FA(self, input_seq):
		"""Проверяет принимает ли полуавтомат входную последовательность.
		Args:
			input_seq (list): последовательность символов 

		Returns:
			bool: 
				True - если полуавтомат принимает input_seq
				False - если полуавтомат не принимает input_seq

		"""
		current_state = str(self.initialState)
		for inp in input_seq:
			for i in range(len(self.transitionList)):
				if str(self.transitionList[i][0]) == str(current_state) and str(self.transitionList[i][1]) == str(inp):
					current_state = self.transitionList[i][2]
					break
			else:
				eprint(f"accept_FA: Error! no such transition: {current_state} {inp}")
				return None
		if int(current_state) in self.finalStates:
			return True
		else:
			return False