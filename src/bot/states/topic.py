from aiogram.fsm.state import StatesGroup, State

class TopicStates(StatesGroup):
    entering_name = State()
    confirming_delete = State()
    renaming = State()

