from enigma.constants import ALPHABET, ROTOR_WIRINGS, ROTOR_NOTCHES

class Rotor:
    """
    Represents one Enigma rotor.

    position: visible rotor window letter (A-Z)
    ring_setting: ring setting letter (A-Z)
    """

    def __init__(self, name, position="A", ring_setting="A"):
        if name not in ROTOR_WIRINGS:
            raise ValueError(f"Unknown rotor: {name}")

        if position not in ALPHABET:
            raise ValueError("Position must be A-Z")

        if ring_setting not in ALPHABET:
            raise ValueError("Ring setting must be A-Z")

        self.name = name
        self.wiring = ROTOR_WIRINGS[name]
        self.notch = ROTOR_NOTCHES[name]

        self.position = ALPHABET.index(position)
        self.ring_setting = ALPHABET.index(ring_setting)

        # Build the inverse wiring for the return path.
        self.inverse_wiring = [0] * 26

        for i, letter in enumerate(self.wiring):
            output = ALPHABET.index(letter)
            self.inverse_wiring[output] = i

    def forward(self, index):
        """Pass a signal through the rotor right to left."""

        offset = self.position - self.ring_setting

        shifted_input = (index + offset) % 26
        wired_output = ALPHABET.index(
            self.wiring[shifted_input]
        )

        return (wired_output - offset) % 26

    def backward(self, index):
        """Pass a signal through the rotor left to right."""

        offset = self.position - self.ring_setting

        shifted_input = (index + offset) % 26
        wired_output = self.inverse_wiring[shifted_input]

        return (wired_output - offset) % 26

    def step(self):
        """Rotate the rotor by one position."""

        self.position = (self.position + 1) % 26

    def at_notch(self):
        """
        Check whether the rotor is at its turnover notch.

        The stored notch letter refers to the rotor's
        visible window position.
        """
        return ALPHABET[self.position] == self.notch

    def get_position(self):
        """Return the current visible rotor position."""
        return ALPHABET[self.position]