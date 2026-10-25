from enigma.constants import ALPHABET


def normalize_text(text):
    """
    Convert text to uppercase and remove
    spaces, punctuation, and non-letters.
    """
    return "".join(
        char for char in text.upper()
        if char in ALPHABET
    )


def find_crib_alignments(ciphertext, crib):
    """
    Find possible positions for a crib in ciphertext.

    Enigma cannot encrypt a letter as itself.

    Returns a list of valid starting offsets,
    using zero-based indexing.
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    if not crib:
        raise ValueError("Crib cannot be empty")

    if len(crib) > len(ciphertext):
        return []

    valid_offsets = []

    for offset in range(len(ciphertext) - len(crib) + 1):
        valid = True

        for i, letter in enumerate(crib):
            if letter == ciphertext[offset + i]:
                valid = False
                break

        if valid:
            valid_offsets.append(offset)

    return valid_offsets


def get_crib_pairs(ciphertext, crib, offset):
    """
    Return aligned plaintext/ciphertext pairs.

    Example:
        [('H', 'X'), ('E', 'Q'), ...]
    """
    ciphertext = normalize_text(ciphertext)
    crib = normalize_text(crib)

    if not crib:
        raise ValueError("Crib cannot be empty")

    if offset < 0 or offset + len(crib) > len(ciphertext):
        raise ValueError("Invalid crib offset")

    return [
        (crib[i], ciphertext[offset + i])
        for i in range(len(crib))
    ]