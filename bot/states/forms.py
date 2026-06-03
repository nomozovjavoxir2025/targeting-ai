"""Finite-state-machine groups for multi-step dialogs."""
from aiogram.fsm.state import State, StatesGroup


class AddTransaction(StatesGroup):
    amount = State()
    category = State()
    note = State()


class AddCategory(StatesGroup):
    name = State()
