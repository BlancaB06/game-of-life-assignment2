import pytest

from von_neumann_gol.domain.adders import full_adder, half_adder, ripple_adder_8bit
from von_neumann_gol.domain.gates import bit_and, bit_nand, bit_not, bit_or, bit_xor
from von_neumann_gol.domain.validators import ValidationError, validate_byte


def test_not_gate():
    assert bit_not(0) == 1
    assert bit_not(1) == 0


@pytest.mark.parametrize(
    ("a", "b", "expected_and", "expected_or", "expected_nand", "expected_xor"),
    [
        (0, 0, 0, 0, 1, 0),
        (0, 1, 0, 1, 1, 1),
        (1, 0, 0, 1, 1, 1),
        (1, 1, 1, 1, 0, 0),
    ],
)
def test_binary_gates_truth_tables(a, b, expected_and, expected_or, expected_nand, expected_xor):
    assert bit_and(a, b) == expected_and
    assert bit_or(a, b) == expected_or
    assert bit_nand(a, b) == expected_nand
    assert bit_xor(a, b) == expected_xor


@pytest.mark.parametrize("invalid", [-1, 2, True, False, "1", None])
def test_gates_reject_invalid_bits(invalid):
    with pytest.raises(ValidationError):
        bit_not(invalid)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        bit_and(invalid, 0)  # type: ignore[arg-type]


def test_half_adder():
    assert (half_adder(0, 0).sum_bit, half_adder(0, 0).carry_out) == (0, 0)
    assert (half_adder(0, 1).sum_bit, half_adder(0, 1).carry_out) == (1, 0)
    assert (half_adder(1, 0).sum_bit, half_adder(1, 0).carry_out) == (1, 0)
    assert (half_adder(1, 1).sum_bit, half_adder(1, 1).carry_out) == (0, 1)


@pytest.mark.parametrize(
    ("a", "b", "cin", "expected_sum", "expected_cout"),
    [
        (0, 0, 0, 0, 0),
        (1, 0, 0, 1, 0),
        (1, 1, 0, 0, 1),
        (1, 1, 1, 1, 1),
    ],
)
def test_full_adder(a, b, cin, expected_sum, expected_cout):
    res = full_adder(a, b, cin)
    assert (res.sum_bit, res.carry_out) == (expected_sum, expected_cout)


def test_ripple_adder_8bit_addition_and_carry():
    # 5 (0b00000101) + 3 (0b00000011) = 8 (0b00001000)
    a = [1, 0, 1, 0, 0, 0, 0, 0]
    b = [1, 1, 0, 0, 0, 0, 0, 0]
    res = ripple_adder_8bit(a, b)
    assert res.bits_lsb_first == [0, 0, 0, 1, 0, 0, 0, 0]
    assert res.carry_out == 0
    assert res.overflow == 0


def test_ripple_adder_8bit_unsigned_carry_out():
    # 255 + 1 = 0 with carry_out=1
    a = [1] * 8
    b = [1] + [0] * 7
    res = ripple_adder_8bit(a, b)
    assert res.bits_lsb_first == [0] * 8
    assert res.carry_out == 1


def test_ripple_adder_8bit_invalid_width():
    with pytest.raises(ValidationError):
        ripple_adder_8bit([0, 1], [0] * 8)


def test_validate_byte_bounds():
    assert validate_byte(0) == 0
    assert validate_byte(255) == 255
    for bad in (-1, 256, True, "0"):
        with pytest.raises(ValidationError):
            validate_byte(bad)  # type: ignore[arg-type]