#!/usr/bin/env python3
"""
Solana seed phrase generator with vanity address support
Works completely offline
"""

import os
import sys
import time
import hmac
import hashlib
import struct
from mnemonic import Mnemonic
from solders.keypair import Keypair
from solders.pubkey import Pubkey
import base58


class SolanaVanityGenerator:
    def __init__(self, pattern="", position="start", strength=128):
        self.pattern = pattern.upper()
        self.position = position.lower()
        self.strength = strength
        self.mnemo = Mnemonic("english")
        self.count = 0
        self.start_time = time.time()
        
    def generate_seed_phrase(self):
        entropy = os.urandom(self.strength // 8)
        return self.mnemo.to_mnemonic(entropy)
    
    def _derive_ed25519_path(self, seed, path):
        hmac_result = hmac.new(b"ed25519 seed", seed, hashlib.sha512).digest()
        key = hmac_result[:32]
        chain_code = hmac_result[32:]
        
        if path.startswith('m/'):
            path = path[2:]
        
        if not path:
            return key
        
        components = path.split('/')
        
        for component in components:
            if not component:
                continue
            
            hardened = component.endswith("'")
            if hardened:
                index = int(component[:-1])
                index |= 0x80000000
            else:
                index = int(component)
            
            if hardened:
                data = b'\x00' + key + struct.pack('>I', index)
            else:
                data = b'\x01' + key + struct.pack('>I', index)
            
            hmac_result = hmac.new(chain_code, data, hashlib.sha512).digest()
            key = hmac_result[:32]
            chain_code = hmac_result[32:]
        
        return key
    
    def seed_to_keypair(self, seed_phrase, derivation_path="m/44'/501'/0'/0'"):
        seed = self.mnemo.to_seed(seed_phrase)
        derived_key = self._derive_ed25519_path(seed, derivation_path)
        keypair = Keypair.from_seed(derived_key)
        return keypair
    
    def check_vanity(self, address):
        if not self.pattern:
            return True
        
        address_upper = address.upper()
        pattern_upper = self.pattern.upper()
        
        if self.position == "start":
            return address_upper.startswith(pattern_upper)
        elif self.position == "end":
            return address_upper.endswith(pattern_upper)
        else:
            return pattern_upper in address_upper
    
    def generate(self):
        print(f"\nSearching for address with pattern: '{self.pattern}' ({self.position})")
        print("Generating... (Ctrl+C to stop)\n")
        
        try:
            while True:
                self.count += 1
                seed_phrase = self.generate_seed_phrase()
                keypair = self.seed_to_keypair(seed_phrase, derivation_path="m/44'/501'/0'/0'")
                pubkey = keypair.pubkey()
                address = str(pubkey)
                
                if self.count % 1000 == 0:
                    elapsed = time.time() - self.start_time
                    rate = self.count / elapsed if elapsed > 0 else 0
                    print(f"\rAttempts: {self.count:,} | Speed: {rate:.0f} addr/sec | Current: {address[:20]}...", end="", flush=True)
                
                if self.check_vanity(address):
                    elapsed = time.time() - self.start_time
                    rate = self.count / elapsed if elapsed > 0 else 0
                    
                    print(f"\n\nFound matching address!")
                    print(f"Statistics:")
                    print(f"   - Attempts: {self.count:,}")
                    print(f"   - Time: {elapsed:.2f} seconds")
                    print(f"   - Speed: {rate:.0f} addresses/sec")
                    print(f"\nSeed phrase ({len(seed_phrase.split())} words):")
                    print(f"   {seed_phrase}")
                    print(f"\nPublic key:")
                    print(f"   {address}")
                    print(f"\nDerivation path (Phantom):")
                    print(f"   m/44'/501'/0'/0'")
                    
                    try:
                        if hasattr(keypair, 'secret_key'):
                            secret_key_bytes = bytes(keypair.secret_key)
                        elif hasattr(keypair, 'secret'):
                            secret_key_bytes = bytes(keypair.secret())
                        else:
                            secret_key_bytes = bytes(keypair)
                        private_key_b58 = base58.b58encode(secret_key_bytes).decode()
                    except Exception as e:
                        private_key_b58 = "Error getting private key: " + str(e)
                    
                    print(f"\nPrivate key (base58):")
                    print(f"   {private_key_b58}")
                    print(f"\nWARNING: Save seed phrase in a secure place!")
                    print(f"\nTip: Use seed phrase to import into Phantom - address will match!")
                    
                    return {
                        'seed_phrase': seed_phrase,
                        'public_key': address,
                        'private_key': private_key_b58,
                        'attempts': self.count,
                        'time': elapsed
                    }
                    
        except KeyboardInterrupt:
            print(f"\n\nGeneration stopped by user")
            print(f"Attempts: {self.count:,}")
            return None
    
    def generate_batch(self, batch_size=10):
        results = []
        
        for i in range(batch_size):
            seed_phrase = self.generate_seed_phrase()
            keypair = self.seed_to_keypair(seed_phrase, derivation_path="m/44'/501'/0'/0'")
            pubkey = keypair.pubkey()
            address = str(pubkey)
            
            try:
                if hasattr(keypair, 'secret_key'):
                    secret_key_bytes = bytes(keypair.secret_key)
                elif hasattr(keypair, 'secret'):
                    secret_key_bytes = bytes(keypair.secret())
                else:
                    secret_key_bytes = bytes(keypair)
                private_key_b58 = base58.b58encode(secret_key_bytes).decode()
            except Exception:
                private_key_b58 = "N/A"
            
            results.append({
                'number': i + 1,
                'seed_phrase': seed_phrase,
                'public_key': address,
                'private_key': private_key_b58
            })
        
        return results
    
    def display_batch(self, results, batch_number=1):
        if batch_number > 1:
            print()
            print("─" * 100)
            print()
        
        for result in results:
            print(f"{result['public_key']} | {result['seed_phrase']}")


def main():
    print("=" * 80)
    print("Solana Seed & Address Generator")
    print("=" * 80)
    print("\nSelect mode:")
    print("  1. Search vanity address (with pattern)")
    print("  2. Generate batch of 10 pairs (seed + public key)")
    print()
    
    mode = input("Select mode [1/2]: ").strip()
    
    strength_input = input("\nSeed phrase length - [12] words or [24] words? [12]: ").strip()
    strength = 256 if strength_input == "24" else 128
    
    if mode == "2":
        batch_size = 10
        
        generator = SolanaVanityGenerator(
            pattern="",
            position="start",
            strength=strength
        )
        
        batch_number = 1
        all_results = []
        
        print()
        
        while True:
            results = generator.generate_batch(batch_size)
            all_results.extend(results)
            
            for i, result in enumerate(results):
                result['number'] = len(all_results) - len(results) + i + 1
            
            generator.display_batch(results, batch_number)
            
            user_input = input().strip()
            
            if user_input.lower() == 'q':
                break
            elif user_input.isdigit():
                choice = int(user_input)
                if 1 <= choice <= len(all_results):
                    selected = all_results[choice - 1]
                    print()
                    print(f"{selected['public_key']} | {selected['seed_phrase']}")
                    print()
                    
                    save = input("Save? [y/N]: ").strip().lower()
                    if save == "y":
                        filename = f"solana_selected_{int(time.time())}.txt"
                        with open(filename, "w", encoding="utf-8") as f:
                            f.write(f"Seed phrase:\n{selected['seed_phrase']}\n\n")
                            f.write(f"Public key:\n{selected['public_key']}\n\n")
                            f.write(f"Private key (base58):\n{selected['private_key']}\n\n")
                            f.write(f"Derivation path: m/44'/501'/0'/0' (Phantom)\n")
                        print(f"Saved: {filename}")
                    print()
                else:
                    print(f"Invalid number (1-{len(all_results)})")
                    print()
            elif user_input == "":
                batch_number += 1
                continue
            else:
                print("Enter - new 10, line number - select, q - exit")
                print()
    
    else:
        print("\nVanity address search settings:")
        
        pattern = input("Enter desired pattern (e.g., SOL, 1, ABC) or Enter for any: ").strip()
        
        if pattern:
            position_input = input("Pattern position - [s]tart or [e]nd? [s]: ").strip().lower()
            position = "start" if not position_input or position_input == "s" else "end"
        else:
            position = "start"
        
        generator = SolanaVanityGenerator(
            pattern=pattern,
            position=position,
            strength=strength
        )
        
        result = generator.generate()
        
        if result:
            save = input("\nSave result to file? [y/N]: ").strip().lower()
            if save == "y":
                filename = f"solana_vanity_{int(time.time())}.txt"
                with open(filename, "w", encoding="utf-8") as f:
                    f.write("=" * 60 + "\n")
                    f.write("Solana Vanity Address\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"Pattern: {pattern or 'any'}\n")
                    f.write(f"Position: {position}\n")
                    f.write(f"Attempts: {result['attempts']:,}\n")
                    f.write(f"Time: {result['time']:.2f} seconds\n\n")
                    f.write(f"Seed phrase:\n{result['seed_phrase']}\n\n")
                    f.write(f"Public key:\n{result['public_key']}\n\n")
                    f.write(f"Private key (base58):\n{result['private_key']}\n")
                print(f"Result saved to {filename}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)
