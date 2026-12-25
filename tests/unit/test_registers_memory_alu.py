import pytest

from von_neumann_gol.domain.alu import ALU, AluOp
from von_neumann_gol.domain.memory import Ram8Bit
from von_neumann_gol.domain.registers import Register8, RegisterBank
from von_neumann_gol.domain.validators import ValidationError


def test_register8_read_write_and_bits():
    reg = Register8("AC")
    assert reg.value == 0
    reg.write_bits_lsb([1, 0, 1, 0, 0, 0, 0, 0])  # 5
    assert reg.value == 5
    assert reg.read_bits_lsb() == [1, 0, 1, 0, 0, 0, 0, 0]
    reg.clear()
    assert reg.value == 0


def test_register_bank_validation():
    bank = RegisterBank(general_purpose_count=2)
    assert bank.get_gp(0).name == "R0"
    with pytest.raises(ValidationError):
        bank.get_gp(2)
    with pytest.raises(ValidationError):
        RegisterBank(0)


def test_ram_read_write_and_load_program():
    ram = Ram8Bit(size=16)
    ram.load_program([10, 20, 30], start_address=2)
    assert ram.read(2) == 10
    assert ram.read(4) == 30
    with pytest.raises(ValidationError):
        ram.load_program([1, 2], start_address=15)


def test_alu_operations():
    alu = ALU()
    assert alu.execute(AluOp.ADD, 12, 8).result == 20
    assert alu.execute(AluOp.SUB, 20, 8).result == 12
    assert alu.execute(AluOp.MUL, 6, 7).result == 42

    div_res = alu.execute(AluOp.DIV, 25, 4)
    assert div_res.result == 6
    assert div_res.remainder == 1
    assert not div_res.div_by_zero

    div_zero = alu.execute(AluOp.DIV, 10, 0)
    assert div_zero.div_by_zero is True
    assert div_zero.result == 0


def test_alu_multiplication_overflow():
    alu = ALU()
    res = alu.execute(AluOp.MUL, 20, 20)
    assert res.overflow == 1