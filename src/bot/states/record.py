from aiogram.fsm.state import StatesGroup, State

class RecordStates(StatesGroup):
    choosing_topic = State()
    entering_content = State()
    entering_deadline = State()
    choosing_reminder = State()
    confirming = State()

