# 🎨 PixelVault: Steganographic Repository Cipher
PixelVault is a lightweight Python CLI utility that allows you to compress an entire source code repository, encrypt it using a passphrase, and transform the raw binary stream directly into a valid, lossless PNG image. On the receiving end, the tool reads the pixel data, decrypts the payload, and completely restores your directory tree.

Unlike traditional steganography that merely appends data to the end of an existing file, PixelVault maps your code's binary data directly onto **RGB pixel values**, generating a distinct visual matrix of encrypted noise.

---

## ✨ Features

- **Direct Byte-to-Pixel Mapping:** Converts `.tar.gz` data arrays directly into standard RGB channels.
- **Lossless Consistency:** Powered by the PNG specification to guarantee zero data corruption during storage.
- **Smart Repo Scanning:** Automatically drops build artifacts, hidden system files, and dependency folders (`node_modules`, `dist`, `__pycache__`, etc.).
- **Size-Bounded Safeguards:** Skips individual source or asset files larger than 0.5 MB to keep the output footprint manageable.
- **Passphrase Security:** Encrypts data arrays with a rolling XOR key stream derived from a SHA-256 hash of your password.
- **Zero External Dependencies:** Built entirely with standard Python modules and standard pixel management.

---

## 🚀 Getting Started

### Prerequisites

You only need Python 3.x and the `Pillow` library for image handling.

```bash
pip install pillow
```

### Installation

Clone this repository or download the execution script:

```bash
git clone https://github.com
cd pixel-vault
```

---
## 💻 Usage

The tool uses a simple sub-command interface (`pack` to secure a repo, `unpack` to retrieve it).

### 1. Convert a Repository into a PNG Image (`pack`)

Provide the path to your code folder, a name for your output image, and a strong password:

```bash
python secure_png_cipher.py pack --repo /path/to/source-code --out encrypted_vault.png --password "YourSecretPassphrase"
```

