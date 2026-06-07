import os
import math
import tarfile
import argparse
import hashlib
from PIL import Image

# Repository filtering configuration
IGNORE_PATTERNS = {'.git', 'node_modules', '__pycache__', 'dist', 'build', '.DS_Store', 'venv'}
MAX_FILE_SIZE = 500 * 1024  # 0.5 MB

def xor_cipher(data: bytes, password: str) -> bytes:
    """Encrypts/Decrypts data using a repeating SHA-256 hash stream of the password."""
    key = hashlib.sha256(password.encode('utf-8')).digest()
    key_len = len(key)
    # Perform a fast byte-by-byte XOR operation against the key stream
    return bytes(b ^ key[i % key_len] for i, b in enumerate(data))

def create_filtered_tarball(repo_path, output_tar_path):
    """Scans the repository and builds a filtered tarball."""
    print(f"[*] Pack: Scanning repository: {repo_path}")
    with tarfile.open(output_tar_path, "w:gz") as tar:
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in IGNORE_PATTERNS]
            for file in files:
                file_path = os.path.join(root, file)
                if any(p in os.path.normpath(file_path).split(os.sep) for p in IGNORE_PATTERNS):
                    continue
                try:
                    if os.path.getsize(file_path) > MAX_FILE_SIZE:
                        continue
                    tar.add(file_path, arcname=os.path.relpath(file_path, repo_path))
                except Exception:
                    pass

def tarball_to_png(tar_path, output_png_path, password):
    """Encrypts the tarball with a password and converts it into a lossless PNG."""
    print(f"[*] Pack: Reading and encrypting tarball...")
    with open(tar_path, "rb") as f:
        raw_data = f.read()
    
    # 1. Encrypt the raw tarball bytes using the password
    encrypted_data = xor_cipher(raw_data, password)
    
    # 2. Add a 4-byte length header of the encrypted payload
    data_len = len(encrypted_data)
    length_bytes = data_len.to_bytes(4, byteorder='big')
    payload = length_bytes + encrypted_data
    
    # 3. Calculate grid dimensions for the PNG image (3 bytes per RGB pixel)
    total_pixels = math.ceil(len(payload) / 3)
    width = math.ceil(math.sqrt(total_pixels))
    height = math.ceil(total_pixels / width)
    
    # 4. Pad data with null bytes to fill the perfect square image grid cleanly
    required_bytes = width * height * 3
    payload += b'\x00' * (required_bytes - len(payload))
    
    # 5. Generate and save the PNG file
    img = Image.frombytes("RGB", (width, height), payload)
    img.save(output_png_path, "PNG")
    print(f"[+] Success: Encrypted visual cipher generated -> {output_png_path}")

def png_to_tarball(png_path, output_tar_path, password):
    """Extracts pixel data from PNG, decrypts it, and restores the original tarball."""
    print(f"[*] Unpack: Extracting byte stream from {png_path}...")
    img = Image.open(png_path)
    if img.mode != "RGB":
        img = img.convert("RGB")
        
    raw_bytes = img.tobytes()
    
    # 1. Read the length header to find the end of the encrypted content
    original_size = int.from_bytes(raw_bytes[:4], byteorder='big')
    encrypted_data = raw_bytes[4:4 + original_size]
    
    # 2. Decrypt the payload back into the original tarball format
    print(f"[*] Unpack: Decrypting payload with password...")
    decrypted_data = xor_cipher(encrypted_data, password)
    
    with open(output_tar_path, "wb") as f:
        f.write(decrypted_data)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Password Protected Byte-to-PNG Cipher Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Pack Command
    pack_parser = subparsers.add_parser("pack", help="Convert a repo into an encrypted PNG")
    pack_parser.add_argument("--repo", required=True, help="Path to code repository")
    pack_parser.add_argument("--out", required=True, help="Path for the output cipher PNG file")
    pack_parser.add_argument("--password", required=True, help="Encryption passphrase")

    # Unpack Command
    unpack_parser = subparsers.add_parser("unpack", help="Decrypt a PNG back into a source repo")
    unpack_parser.add_argument("--img", required=True, help="Path to the cipher PNG image")
    unpack_parser.add_argument("--out", required=True, help="Directory to extract files into")
    unpack_parser.add_argument("--password", required=True, help="Decryption passphrase")

    args = parser.parse_args()

    if args.command == "pack":
        temp_tar = "temp_secure_payload.tar.gz"
        create_filtered_tarball(args.repo, temp_tar)
        tarball_to_png(temp_tar, args.out, args.password)
        if os.path.exists(temp_tar):
            os.remove(temp_tar)
            
    elif args.command == "unpack":
        temp_tar = "recovered_secure_payload.tar.gz"
        png_to_tarball(args.img, temp_tar, args.password)
        
        print(f"[*] Unpack: Unzipping repository files...")
        try:
            with tarfile.open(temp_tar, "r:gz") as tar:
                tar.extractall(path=args.out)
            print(f"[+] Success! Decrypted repository deployed to: {args.out}")
        except Exception:
            print(f"[-] Error: Extraction failed. The password was likely incorrect, corrupting the archive binary structure.")
        finally:
            if os.path.exists(temp_tar):
                os.remove(temp_tar)

