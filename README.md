# Solana Vanity Address Generator

Offline tool for generating Solana seed phrases and finding vanity addresses with custom patterns. Works entirely on your machine. No network connection required.

**Note:** Currently supports Solana only.

## Features

- Generate BIP39 seed phrases (12 or 24 words)
- Search for vanity addresses matching specific patterns
- Batch generation mode for browsing multiple addresses
- Cryptographically secure using `os.urandom`
- BIP44 derivation compatible with Phantom wallet
- Save results to file
- Minimal dependencies, easy setup on Windows

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the script:

```bash
python solana.py
```

### Mode 1: Vanity Address Search

Search for addresses containing a specific pattern at the start or end.

- Enter your desired pattern (e.g., "SOL", "1", "ABC") or press Enter for any address
- Choose position: start or end (if pattern specified)
- Select seed phrase length: 12 or 24 words (default: 12)

The generator will keep searching until it finds a match. Press Ctrl+C to stop. Longer patterns take more time.

### Mode 2: Batch Generation

Generate batches of 10 addresses at a time for visual browsing.

- View all generated addresses
- Press Enter to generate another batch of 10
- Select a favorite by entering its number from any batch
- Save the selected seed phrase and address
- Type `q` to exit

## Examples

**Find an address starting with "SOL":**
- Select mode 1
- Pattern: `SOL`
- Position: `start`

**Browse multiple addresses:**
- Select mode 2
- Press Enter repeatedly to generate batches of 10 addresses
- Enter a number (from any batch) to select an address
- Type `q` to exit

## Security

This tool runs completely offline. All generation uses cryptographically secure randomness. However:

- Always store your seed phrase securely
- Never share your seed phrase or private key
- Consider using a hardware wallet for long-term storage
- Delete temporary files after use

## Technical Details

- Uses SLIP-10 derivation for Ed25519 keys
- Derivation path: `m/44'/501'/0'/0'` (Phantom compatible)
- Import seed phrases directly into Phantom wallet
- Addresses generated here will match Phantom when imported

## Requirements

- Python 3.7+
- See `requirements.txt` for dependencies
