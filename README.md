# Enigma & Bombe Simulator

An interactive Python application demonstrating the historical Enigma cipher machine and the cryptanalytic principles behind the Turing–Welchman Bombe.

## Project Overview

This project implements a three-rotor Enigma I simulator alongside a logical simulation of Bombe-style cryptanalysis.

The application allows users to encrypt and decrypt messages, investigate suspected plaintext fragments (cribs), analyze menu graphs, search rotor positions, and recover plugboard configurations consistent with the ciphertext.

The project is intended for educational use and is not a mechanical or electrical reproduction of the historical Bombe.

## Features

### Enigma Simulator
- Three configurable Enigma rotors
- Rotor stepping, including double-stepping
- Ring settings and starting positions
- Reflector and plugboard configuration
- Encryption and decryption using the same machine process

### Bombe Cryptanalysis
- Crib alignment and rejection of impossible alignments
- Construction of crib menu graphs
- Menu-based constraint propagation
- Search across candidate rotor positions
- Plugboard recovery using backtracking
- Candidate verification against the Enigma simulator
- Bounded integrated search

### Interactive Interface
- Streamlit application
- Enigma simulation and Bombe cryptanalysis tabs
- Search performance metrics
- Verified configuration tables
- Plugboard pair distribution
- Interactive menu visualization
- CSV export of recovered configurations

## Technologies

- Python 3.12
- Streamlit
- NetworkX
- pytest
- Matplotlib

## Installation

Clone the repository and navigate to its directory.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Running the Application

```powershell
streamlit run app.py
```

## Running Tests

```powershell
python -m pytest -v
```

Latest local validation: **80 tests passed**.

## Example Demonstration

**Enigma configuration:**
- Rotors: I-II-III
- Starting positions: AAA
- Ring settings: AAA
- Reflector: B
- Plugboard: AV

**Plaintext:** `HELLOWORLD`

**Ciphertext:** `ILBDVVMTVZ`

The integrated Bombe search can identify configurations consistent with the known crib and verify them by running the Enigma simulation.

## Validation

The project includes tests for rotor operations, encryption/decryption, crib alignment, menu construction, constraint propagation, and candidate verification.

A second validation example uses `WEATHERREPORT` with five plugboard connections. The solver successfully identifies configurations that reproduce the crib and accepts the original plugboard when supplied.

## Limitations

- The Bombe component models logical cryptanalytic principles rather than the full historical hardware.
- A short crib may produce multiple valid configurations.
- Verification against a crib does not guarantee recovery of the unique original Enigma key.
- Search limits can prevent some valid configurations from being enumerated.
- Rotor orders, ring settings, and reflectors are configured rather than exhaustively searched by the integrated demonstration.

## Educational Purpose

The project demonstrates how rotor-based encryption, known-plaintext analysis, graph constraints, and systematic search interact in classical cryptanalysis.

## Historical Accuracy and Design Decisions

### Enigma Machine

The simulator models the main operations of the three-rotor Enigma I machine:

- Historical rotor wirings and reflector mappings
- Rotor stepping, including the double-stepping mechanism
- Configurable starting positions and ring settings
- Reciprocal plugboard connections
- Symmetric encryption and decryption

The implementation has been tested against known Enigma behavior and automated unit tests.

### Bombe Cryptanalysis

The cryptanalysis component is inspired by the logical principles of the Turing–Welchman Bombe.

It implements:

1. **Crib alignment:** Rejecting alignments where a plaintext letter matches its ciphertext counterpart.
2. **Menu construction:** Representing relationships between crib and ciphertext letters as a graph.
3. **Constraint propagation:** Inferring plugboard relationships from rotor transformations.
4. **Backtracking:** Exploring additional assignments when the menu does not fully determine the plugboard.
5. **Candidate verification:** Testing proposed configurations against the Enigma simulator.

### Historical Simplifications

The project does not reproduce the physical Bombe's drums, electrical circuits, diagonal board, or mechanical operation.

Instead, it uses software-based constraint solving to demonstrate similar cryptanalytic reasoning.

The integrated demonstration searches selected rotor starting positions while holding rotor order, ring settings, and reflector fixed.

### Interpretation of Results

A verified configuration is one that reproduces the supplied crib at the selected alignment.

It is not necessarily the original Enigma configuration.

Short cribs and disconnected menu graphs can produce multiple valid solutions. Search limits may also prevent the program from discovering every possible configuration.

Consequently, the simulator should be understood as an educational model of Bombe-inspired cryptanalysis rather than a complete historical Bombe reconstruction.