from enigma.constants import ALPHABET


class Plugboard:
    """
    Enigma plugboard (Steckerbrett).

    Example:
        Plugboard("AV BS CG")

    This connects:
        A <-> V
        B <-> S
        C <-> G
    """

    def __init__(self, connections=""):
        self.mapping = list(range(26))

        if not connections.strip():
            return

        pairs = connections.upper().split()
        used_letters = set()

        if len(pairs) > 13:
            raise ValueError("Too many plugboard pairs")

        for pair in pairs:
            if len(pair) != 2:
                raise ValueError(
                    f"Invalid plugboard pair: {pair}"
                )

            a, b = pair

            if a not in ALPHABET or b not in ALPHABET:
                raise ValueError(
                    "Plugboard letters must be A-Z"
                )

            if a == b:
                raise ValueError(
                    "A letter cannot connect to itself"
                )

            if a in used_letters or b in used_letters:
                raise ValueError(
                    "A letter cannot appear in multiple pairs"
                )

            used_letters.update([a, b])

            index_a = ALPHABET.index(a)
            index_b = ALPHABET.index(b)

            self.mapping[index_a] = index_b
            self.mapping[index_b] = index_a

    def swap(self, index):
        """Swap a letter index through the plugboard."""
        return self.mapping[index]