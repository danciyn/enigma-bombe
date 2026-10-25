# Test 1

import pytest

from enigma.plugboard import Plugboard
from enigma.machine import Reflector


def test_plugboard_swaps_letters():
    plugboard = Plugboard("AV BS CG")

    assert plugboard.swap(0) == 21  # A -> V
    assert plugboard.swap(21) == 0  # V -> A

    assert plugboard.swap(1) == 18  # B -> S
    assert plugboard.swap(18) == 1  # S -> B


def test_unconnected_letters_unchanged():
    plugboard = Plugboard("AV")

    assert plugboard.swap(2) == 2  # C -> C


def test_plugboard_is_reciprocal():
    plugboard = Plugboard("AV BS CG DL FU")

    for index in range(26):
        swapped = plugboard.swap(index)
        assert plugboard.swap(swapped) == index


def test_invalid_plugboard():
    with pytest.raises(ValueError):
        Plugboard("AA")

    with pytest.raises(ValueError):
        Plugboard("AB AC")

    with pytest.raises(ValueError):
        Plugboard("ABC")


def test_reflector_is_reciprocal():
    reflector = Reflector("B")

    for index in range(26):
        reflected = reflector.reflect(index)

        assert reflector.reflect(reflected) == index
        assert reflected != index


# Test 2

from enigma.machine import EnigmaMachine


def test_historical_encryption_vector():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        reflector="B",
        positions="AAA",
        rings="AAA",
        plugboard=""
    )

    assert machine.encrypt("AAAAA") == "BDZGO"


def test_encrypt_decrypt():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard="AV BS CG DL FU"
    )

    plaintext = "HELLOWORLD"

    ciphertext = machine.encrypt(plaintext)

    machine.reset()

    decrypted = machine.encrypt(ciphertext)

    assert decrypted == plaintext


def test_repeated_letters_change():
    machine = EnigmaMachine()

    ciphertext = machine.encrypt("AAAAA")

    assert len(set(ciphertext)) > 1


def test_rotor_positions_after_encryption():
    machine = EnigmaMachine(positions="AAA")

    machine.encrypt("AAAAA")

    assert machine.get_positions() == "AAF"


def test_double_stepping():
    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="ADV"
    )

    machine.encrypt_character("A")
    assert machine.get_positions() == "AEW"

    machine.encrypt_character("A")
    assert machine.get_positions() == "BFX"


def test_reset():
    machine = EnigmaMachine(positions="ABC")

    machine.encrypt("HELLO")
    machine.reset()

    assert machine.get_positions() == "ABC"
