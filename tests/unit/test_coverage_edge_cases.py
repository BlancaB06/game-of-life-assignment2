import pytest

from von_neumann_gol.domain.adders import full_adder, half_adder, ripple_adder_8bit
from von_neumann_gol.domain.alu import ALU, AluOp
from von_neumann_gol.domain.gates import bit_and, bit_nand, bit_not, bit_or, bit_xor
from von_neumann_gol.domain.memory import Ram8Bit
from von_neumann_gol.domain.registers import Register8, RegisterBank, bits_lsb_to_byte, byte_to_bits_lsb
from von_neumann_gol.domain.validators import ValidationError, validate_bit, validate_bit_width, validate_byte


@pytest.mark.parametrize("bad", [True, False, 1.5, "0", None])
def test_validators_reject_non_int_and_booleans(bad):
    with pytest.raises(ValidationError):
        validate_bit(bad)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        validate_byte(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_width", ["not-a-list", 123, None])
def test_validate_bit_width_rejects_non_sequence(bad_width):
    with pytest.raises(ValidationError):
        validate_bit_width(bad_width)  # type: ignore[arg-type]


def test_validate_bit_width_valid_tuple_and_bad_element():
    assert validate_bit_width((0, 1, 0, 1), width=4) == [0, 1, 0, 1]
    with pytest.raises(ValidationError):
        validate_bit_width([0, 2, 0, 1], width=4)


def test_gates_second_operand_validation():
    with pytest.raises(ValidationError):
        bit_or(0, 2)
    with pytest.raises(ValidationError):
        bit_xor(1, -1)
    with pytest.raises(ValidationError):
        bit_nand(0, True)  # type: ignore[arg-type]


def test_adders_invalid_carry_and_overflow_flags():
    with pytest.raises(ValidationError):
        full_adder(0, 1, carry_in=2)
    with pytest.raises(ValidationError):
        ripple_adder_8bit([0] * 8, [0] * 8, carry_in=-1)

    # 127 (0x7F) + 1 (0x01) = 128 (0x80) -> signed overflow=1, carry_out=0
    a_127 = byte_to_bits_lsb(127)
    b_1 = byte_to_bits_lsb(1)
    res = ripple_adder_8bit(a_127, b_1)
    assert bits_lsb_to_byte(res.bits_lsb_first) == 128
    assert res.overflow == 1
    assert res.carry_out == 0

    # Half adder explicit 0/1 coverage
    assert half_adder(1, 0).sum_bit == 1


def test_registers_bank_reset_and_invalid_inputs():
    bank = RegisterBank(general_purpose_count=2)
    bank.ac.write(15)
    bank.pc.write(4)
    bank.mar.write(2)
    bank.mdr.write(9)
    bank.get_gp(1).write(77)

    bank.reset_all()
    assert bank.ac.value == 0
    assert bank.pc.value == 0
    assert bank.mar.value == 0
    assert bank.mdr.value == 0
    assert bank.get_gp(1).value == 0

    with pytest.raises(ValidationError):
        bank.get_gp(True)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        bank.get_gp(-1)
    with pytest.raises(ValidationError):
        RegisterBank(True)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        Register8("X", _value=300)


def test_ram_bounds_clear_snapshot_and_invalid_program():
    with pytest.raises(ValidationError):
        Ram8Bit(0)
    with pytest.raises(ValidationError):
        Ram8Bit(300)
    with pytest.raises(ValidationError):
        Ram8Bit(True)  # type: ignore[arg-type]

    ram = Ram8Bit(size=8)
    ram.write(3, 42)
    assert ram.size == 8
    assert ram.snapshot()[3] == 42

    with pytest.raises(ValidationError):
        ram.read(8)
    with pytest.raises(ValidationError):
        ram.write(8, 1)
    with pytest.raises(ValidationError):
        ram.load_program("abc")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        ram.load_program([1, 2, 3], start_address=7)

    ram.clear()
    assert ram.snapshot() == [0] * 8


def test_alu_flags_edge_cases_and_invalid_op():
    alu = ALU()

    # Zero flag on ADD/SUB/MUL/DIV
    assert alu.execute(AluOp.ADD, 0, 0).zero == 1
    assert alu.execute(AluOp.SUB, 5, 5).zero == 1
    assert alu.execute(AluOp.SUB, 0, 1).carry == 1
    assert alu.execute(AluOp.MUL, 0, 99).zero == 1
    assert alu.execute(AluOp.DIV, 0, 5).zero == 1

    # MUL overflow on shift-left carry-out (e.g. 200 * 2)
    mul_shift_overflow = alu.execute(AluOp.MUL, 200, 2)
    assert mul_shift_overflow.overflow == 1

    # Invalid op
    with pytest.raises(ValidationError):
        alu.execute("INVALID", 1, 1)  # type: ignore[arg-type]