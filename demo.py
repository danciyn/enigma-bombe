from enigma.machine import EnigmaMachine


def main():
    print("=" * 45)
    print("       ENIGMA I MACHINE SIMULATOR")
    print("=" * 45)

    machine = EnigmaMachine(
        rotors=("I", "II", "III"),
        reflector="B",
        positions="AAA",
        rings="AAA",
        plugboard="AV BS CG DL FU"
    )

    print("\nMachine configuration:")
    print("Rotors: I - II - III")
    print("Reflector: B")
    print("Starting positions: AAA")
    print("Ring settings: AAA")
    print("Plugboard: AV BS CG DL FU")

    plaintext = input("\nEnter a message: ")

    ciphertext = machine.encrypt(plaintext)

    print("\nEncrypted message:", ciphertext)
    print("Final rotor positions:", machine.get_positions())

    # Reset to the same initial settings.
    machine.reset()

    decrypted = machine.encrypt(ciphertext)

    print("\nDecrypted message:", decrypted)
    print("Decryption successful:",
          decrypted == "".join(
              c for c in plaintext.upper()
              if "A" <= c <= "Z"
          ))


if __name__ == "__main__":
    main()