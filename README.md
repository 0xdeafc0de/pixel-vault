# PixelVault: Steganographic Repository Cipher
PixelVault is a lightweight Python CLI utility that allows you to compress an entire source code repository, encrypt it using a passphrase, and transform the raw binary stream directly into a valid, lossless PNG image. On the receiving end, the tool reads the pixel data, decrypts the payload, and completely restores your directory tree.

Unlike traditional steganography that merely appends data to the end of an existing file, PixelVault maps your code's binary data directly onto **RGB pixel values**, generating a distinct visual matrix of encrypted noise.

---

## Features

- **Direct Byte-to-Pixel Mapping:** Converts `.tar.gz` data arrays directly into standard RGB channels.
- **Lossless Consistency:** Powered by the PNG specification to guarantee zero data corruption during storage.
- **Smart Repo Scanning:** Automatically drops build artifacts, hidden system files, and dependency folders (`node_modules`, `dist`, `__pycache__`, etc.).
- **Size-Bounded Safeguards:** Skips individual source or asset files larger than 0.5 MB to keep the output footprint manageable.
- **Passphrase Security:** Encrypts data arrays with a rolling XOR key stream derived from a SHA-256 hash of your password.
- **Zero External Dependencies:** Built entirely with standard Python modules and standard pixel management.

---

## Getting Started

### Prerequisites

You only need Python 3.x and the `Pillow` library for image handling.

```bash
pip install pillow
```

### Installation

Clone this repository or download the execution script:

```bash
git clone https://github.com/0xdeafc0de/pixel-vault
cd pixel-vault
```

---
## Usage

The tool uses a simple sub-command interface (`pack` to secure a repo, `unpack` to retrieve it).

### 1. Convert a Repository into a PNG Image (`pack`)

Provide the path to your code folder, a name for your output image, and a strong password:

```bash
python secure_png_cipher.py pack --repo /path/to/source-code --out encrypted_vault.png --password "YourSecretPassphrase"
```

*What happens under the hood:*
1. The tool structures your repository files into a memory-efficient tarball.
2. It filters out unwanted dependencies and large binaries.
3. The compressed stream is encrypted using the SHA-256 password scheme.
4. An optimization header is attached, and the stream maps cleanly onto a square PNG matrix.

### 2. Extract Source Code Back from the Image (`unpack`)

Provide the path to your generated PNG image, a target output directory, and the exact matching password:

```bash
python secure_png_cipher.py unpack --img encrypted_vault.png --out ./restored-project --password "YourSecretPassphrase"
```

>  **Note on Passwords:** If an incorrect password is entered, the decryption layer will yield invalid binary data. The underlying parser will catch this irregularity and safely abort compilation before writing corrupted assets to your disk.

---

## How It Works

1. **The Padding Shield:** Because file byte structures rarely line up perfectly with a geometric pixel grid (Width × Height × 3 Channels), the script calculates the exact payload size and embeds a **4-byte length prefix** right at the beginning of the file. This allows the extractor to discard empty padding bytes safely.
2. **Lossless Channel Enforcement:** Standard images like JPEGs throw away microscopic blocks of data to minimize storage costs (lossy compression). PixelVault mandates PNG formatting to ensure every pixel value remains bit-perfect down to the single digit.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
