# Test 1

from enigma.constants import (
    ALPHABET,
    ROTOR_WIRINGS,
    ROTOR_NOTCHES,
    REFLECTOR_WIRINGS,
)


def test_rotor_wirings_are_permutations():
    for name, wiring in ROTOR_WIRINGS.items():
        assert len(wiring) == 26
        assert set(wiring) == set(ALPHABET)


def test_notches_are_valid():
    for name, notch in ROTOR_NOTCHES.items():
        assert notch in ALPHABET
        assert name in ROTOR_WIRINGS


def test_reflector_is_reciprocal():
    wiring = REFLECTOR_WIRINGS["B"]

    for i, letter in enumerate(ALPHABET):
        output_index = ALPHABET.index(wiring[i])

        # If A maps to Y, then Y must map to A.
        assert wiring[output_index] == letter

        # No letter can map to itself.
        assert wiring[i] != letter


# Test 2

from enigma.rotor import Rotor


def test_rotor_forward():
    rotor = Rotor("I", position="A", ring_setting="A")

    # Rotor I maps A to E at its default position.
    assert rotor.forward(0) == 4


def test_rotor_backward():
    rotor = Rotor("I", position="A", ring_setting="A")

    # The reverse path must undo the forward path.
    assert rotor.backward(4) == 0


def test_rotor_forward_backward_all_letters():
    for name in ROTOR_WIRINGS:
        for position in "ABCXYZ":
            for ring in "ABM":
                rotor = Rotor(
                    name,
                    position=position,
                    ring_setting=ring
                )

                for index in range(26):
                    encrypted = rotor.forward(index)
                    decrypted = rotor.backward(encrypted)

                    assert decrypted == index


def test_rotor_step():
    rotor = Rotor("I", position="A")

    rotor.step()
    assert rotor.get_position() == "B"

    # Verify wraparound.
    rotor = Rotor("I", position="Z")
    rotor.step()
    assert rotor.get_position() == "A"


def test_rotor_notch():
    rotor = Rotor("I", position="Q")

    assert rotor.at_notch() is True

    rotor.step()

    assert rotor.at_notch() is False
