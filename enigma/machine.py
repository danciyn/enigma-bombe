from enigma.constants import ALPHABET, REFLECTOR_WIRINGS
from enigma.rotor import Rotor
from enigma.plugboard import Plugboard

class Reflector:
    """
    Enigma reflector.

    The reflector sends the signal back through
    the rotors in the opposite direction.
    """

    def __init__(self, name="B"):
        if name not in REFLECTOR_WIRINGS:
            raise ValueError(f"Unknown reflector: {name}")

        self.name = name
        self.wiring = REFLECTOR_WIRINGS[name]

    def reflect(self, index):
        return ALPHABET.index(self.wiring[index])


class EnigmaMachine:
    """
    Three-rotor Enigma I machine.

    Rotor order is LEFT to RIGHT.
    Example: ("I", "II", "III")
    """

    def __init__(
        self,
        rotors=("I", "II", "III"),
        reflector="B",
        positions="AAA",
        rings="AAA",
        plugboard=""
    ):
        if len(rotors) != 3 or len(set(rotors)) != 3:
            raise ValueError("Choose three distinct rotors")

        if len(positions) != 3 or len(rings) != 3:
            raise ValueError("Positions and rings must have 3 letters")

        self.rotors = [
            Rotor(name, position, ring)
            for name, position, ring in zip(
                rotors, positions, rings
            )
        ]

        self.reflector = Reflector(reflector)
        self.plugboard = Plugboard(plugboard)

        self.initial_positions = positions

    def step_rotors(self):
        """
        Authentic Enigma double-stepping behavior.

        Rotor indices:
        0 = left
        1 = middle
        2 = right
        """
        left, middle, right = self.rotors

        # Check notches BEFORE moving the rotors.
        middle_at_notch = middle.at_notch()
        right_at_notch = right.at_notch()

        # Middle rotor advances if the right rotor
        # reaches its notch OR the middle rotor
        # is at its own notch.
        if right_at_notch or middle_at_notch:
            middle.step()

        # Left rotor advances when the middle
        # rotor is at its notch.
        if middle_at_notch:
            left.step()

        # Right rotor advances on every keypress.
        right.step()

    def encrypt_character(self, letter):
        """Encrypt one uppercase alphabetic character."""

        if letter not in ALPHABET:
            raise ValueError("Only A-Z letters are supported")

        # Enigma steps BEFORE encryption.
        self.step_rotors()

        index = ALPHABET.index(letter)

        # Plugboard: input.
        index = self.plugboard.swap(index)

        # Right -> Middle -> Left.
        for rotor in reversed(self.rotors):
            index = rotor.forward(index)

        # Reflector.
        index = self.reflector.reflect(index)

        # Left -> Middle -> Right.
        for rotor in self.rotors:
            index = rotor.backward(index)

        # Plugboard: output.
        index = self.plugboard.swap(index)

        return ALPHABET[index]

    def encrypt(self, message):
        """
        Encrypt a message.

        Spaces and punctuation are removed.
        The machine maintains rotor state between calls.
        """
        normalized = "".join(
            char for char in message.upper()
            if char in ALPHABET
        )

        return "".join(
            self.encrypt_character(char)
            for char in normalized
        )

    def reset(self):
        """Restore the original rotor positions."""

        for rotor, position in zip(
            self.rotors, self.initial_positions
        ):
            rotor.position = ALPHABET.index(position)

    def get_positions(self):
        """Return the current rotor window letters."""
        return "".join(
            rotor.get_position()
            for rotor in self.rotors
        )