
import time

from enigma.machine import EnigmaMachine
from bombe.search import search_bombe
from bombe.verify import classify_candidate


def main():
    plaintext = "HELLOWORLD"

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        positions="AAA",
        rings="AAA",
        plugboard=""
    )

    ciphertext = machine.encrypt(plaintext)

    positions = [
        a + b + c
        for a in "ABC"
        for b in "ABC"
        for c in "ABCDE"
    ]

    print("=" * 50)
    print("BOMBE SEARCH BENCHMARK")
    print("=" * 50)

    print(f"Ciphertext: {ciphertext}")
    print(f"Crib: {plaintext}")
    print(f"Positions tested: {len(positions)}")

    start = time.perf_counter()

    candidates = search_bombe(
        ciphertext=ciphertext,
        crib=plaintext,
        candidate_positions=positions,
    )

    elapsed = time.perf_counter() - start

    print(f"\nCandidates found: {len(candidates)}")
    print(f"Elapsed time: {elapsed:.3f} seconds")

    if elapsed > 0:
        print(
            f"Search rate: "
            f"{len(positions) / elapsed:.1f} "
            f"starting positions/second"
        )


    status_counts = {
        "verified": 0,
        "incomplete": 0,
        "invalid": 0,
    }

    for candidate in candidates:
        status = classify_candidate(
            ciphertext,
            plaintext,
            candidate,
        )
        status_counts[status] += 1

    print("\nCandidate classification:")
    print("Verified:", status_counts["verified"])
    print("Incomplete:", status_counts["incomplete"])
    print("Invalid:", status_counts["invalid"])

    recovered = [
        candidate
        for candidate in candidates
        if candidate["positions"] == "AAA"
        and classify_candidate(
            ciphertext, plaintext, candidate
        ) == "verified"
    ]

    print(
        "\nOriginal position verified:",
        bool(recovered)
    )


if __name__ == "__main__":
    main()
