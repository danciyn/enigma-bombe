from enigma.machine import EnigmaMachine
from bombe.search import search_bombe
from bombe.verify import verify_candidate, mapping_to_pairs


def main():
    print("=" * 55)
    print("       TURING-WELCHMAN BOMBE SIMULATION")
    print("=" * 55)

    plaintext = "HELLOWORLD"

    secret_machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        reflector="B",
        plugboard=""
    )

    ciphertext = secret_machine.encrypt(plaintext)

    print("\nIntercepted ciphertext:", ciphertext)
    print("Known plaintext crib:", plaintext)

    print("\nSearching candidate rotor positions...")

    candidates = search_bombe(
        ciphertext=ciphertext,
        crib=plaintext,
        rotors=("I", "II", "III"),
        rings="AAA",
        reflector="B",
        candidate_positions=[
            "AAA", "AAB", "AAC", "AAD", "AAE"
        ],
    )

    print(f"\nCandidates surviving propagation: {len(candidates)}")

    verified = []

    for candidate in candidates:
        if verify_candidate(ciphertext, plaintext, candidate):
            verified.append(candidate)

    print(f"Candidates verified: {len(verified)}")

    print("\nVerified configurations:")

    for candidate in verified[:10]:
        print(
            f"Positions: {candidate['positions']} | "
            f"Offset: {candidate['crib_offset']} | "
            f"Plugboard: "
            f"{mapping_to_pairs(candidate['plugboard_mapping'])}"
        )

    if any(c["positions"] == "AAA" for c in verified):
        print("\nSUCCESS: Original rotor position recovered!")
    else:
        print("\nOriginal position not verified in this run.")


if __name__ == "__main__":
    main()
