"""
Historical wiring configurations for the Enigma I machine.

Each rotor contains a permutation of the alphabet.
The notch determines when the rotor triggers the next rotor.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Enigma I rotor wirings.
ROTOR_WIRINGS = {
    "I":   "EKMFLGDQVZNTOWYHXUSPAIBRCJ",
    "II":  "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    "III": "BDFHJLCPRTXVZNYEIWGAKMUSQO",
    "IV":  "ESOVPZJAYQUIRHXLNFTGKDCMWB",
    "V":   "VZBRGITYUPSDNHLXAWMJQOFECK",
}

# Turnover notches, represented by window letters
# for ring setting A.
ROTOR_NOTCHES = {
    "I": "Q",
    "II": "E",
    "III": "V",
    "IV": "J",
    "V": "Z",
}

# Enigma reflector B.
REFLECTOR_WIRINGS = {
    "B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
}