import os
import math
import tarfile
import argparse
from PIL import Image

# Repository filtering configuration
IGNORE_PATTERNS = {'.git', 'node_modules', '__pycache__', 'dist', 'build', '.DS_Store', 'venv'}
MAX_FILE_SIZE = 500 * 1024  # 0.5 MB in bytes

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

def tarball_to_png(tar_path, output_png_path):
    """Converts the raw bytes of a tarball into a lossless RGB PNG image."""
    print(f"[*] Pack: Converting {tar_path} bytes to PNG pixels...")
    with open(tar_path, "rb") as f:
        data = f.read()
    
    data_len = len(data)
    
    # We store the 4-byte original length at the very beginning of the pixel array
    # This prevents junk padding bytes at the end from corrupting the tarball extraction
    length_bytes = data_len.to_bytes(4, byteorder='big')
    payload = length_bytes + data
    
    # Each RGB pixel holds 3 bytes. Calculate total pixels needed.
    total_bytes = len(payload)
    total_pixels = math.ceil(total_bytes / 3)
    
    # Target a roughly square image grid
    width = math.ceil(math.sqrt(total_pixels))
    height = math.ceil(total_pixels / width)
    
    # Pad the payload with zeroes to completely fill the width * height grid
    required_bytes = width * height * 3
    padding_needed = required_bytes - total_bytes
    payload += b'\x00' * padding_needed
    
    # Create the image from raw RGB bytes
    img = Image.frombytes("RGB", (width, height), payload)
    img.save(output_png_path, "PNG")
    print(f"[+] Success: Visual cipher generated -> {output_png_path} ({width}x{height} px)")

def png_to_tarball(png_path, output_tar_path):
    """Extracts the original tarball bytes from the PNG pixels."""
    print(f"[*] Unpack: Extracting byte stream from {png_path}...")
    img = Image.open(png_path)
    
    if img.mode != "RGB":
        img = img.convert("RGB")
        
    # Get all raw bytes from the pixel array
    raw_bytes = img.tobytes()
    
    # Extract the original file size from the first 4 bytes
    original_size = int.from_bytes(raw_bytes[:4], byteorder='big')
    
    # Extract exactly that many bytes following the size header
    tar_data = raw_bytes[4:4 + original_size]
    
    with open(output_tar_path, "wb") as f:
        f.write(tar_data)
    print(f"[+] Success: Tarball recovered -> {output_tar_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Direct Byte-to-PNG Cipher Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Pack Command
    pack_parser = subparsers.add_parser("pack", help="Convert a repo into a PNG image")
    pack_parser.add_argument("--repo", required=True, help="Path to code repository")
    pack_parser.add_argument("--out", required=True, help="Path for the generated cipher PNG file")

    # Unpack Command
    unpack_parser = subparsers.add_parser("unpack", help="Convert a PNG back into a source repo")
    unpack_parser.add_argument("--img", required=True, help="Path to the cipher PNG image")
    unpack_parser.add_argument("--out", required=True, help="Directory to extract the repository files into")

    args = parser.parse_args()

    if args.command == "pack":
        temp_tar = "temp_payload.tar.gz"
        create_filtered_tarball(args.repo, temp_tar)
        tarball_to_png(temp_tar, args.out)
        if os.path.exists(temp_tar):
            os.remove(temp_tar)
            
    elif args.command == "unpack":
        temp_tar = "recovered_payload.tar.gz"
        png_to_tarball(args.img, temp_tar)
        
        print(f"[*] Unpack: Extracting files from tarball...")
        try:
            with tarfile.open(temp_tar, "r:gz") as tar:
                tar.extractall(path=args.out)
            print(f"[+] Success! Clean repository deployed to: {args.out}")
        except Exception as e:
            print(f"[-] Extraction Error: {e}")
        finally:
            if os.path.exists(temp_tar):
                os.remove(temp_tar)

