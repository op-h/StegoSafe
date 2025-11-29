# StegoSafe
## AI-Powered Steganography-as-a-Service

**Designed by OPH/K**

---

## What is Steganography?

- **Art of hiding information** inside other information
- Messages hidden in plain sight
- Unlike encryption, which scrambles data
- **Steganography conceals** the existence of the message itself

---

## The Problem

### Traditional Steganography Challenges:

- ❌ Requires technical expertise
- ❌ Complex command-line tools
- ❌ No built-in encryption
- ❌ Difficult to share securely
- ❌ Limited cipher options

---

## Our Solution: StegoSafe

### A Modern Web-Based Platform

✅ **User-friendly interface**  
✅ **Multiple encryption methods**  
✅ **Browser-based operation**  
✅ **Secure by design**  
✅ **No installation required**

---

## Key Features

### 1. Multi-Layer Security
- 8 different encryption algorithms
- Caesar, Vigenere, Hill, AES-256, and more
- Key verification system

### 2. LSB Steganography
- Least Significant Bit algorithm
- Invisible to human eye
- Preserves image quality

### 3. Security First
- Input validation and sanitization
- XSS protection
- File type verification
- Image size constraints

---

## System Architecture

```
┌─────────────┐
│   Browser   │ ← User Interface
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Flask API   │ ← Backend Server
└──────┬──────┘
       │
       ├──→ [Encryption Engine]
       ├──→ [LSB Steganography]
       └──→ [Security Layer]
```

---

## Encryption Methods Supported

### Educational Ciphers
- **Caesar Cipher** - Shift-based substitution
- **Vigenere Cipher** - Keyword-based poly-alphabetic
- **Substitution Cipher** - Complete alphabet mapping

### Advanced Ciphers
- **Hill Cipher** - Matrix-based encryption
- **Affine Cipher** - Mathematical transformation
- **Playfair Cipher** - Digraph substitution
- **Transposition Cipher** - Column-based rearrangement

### Military-Grade
- **AES-256** - Advanced Encryption Standard

---

## How It Works: Encryption

### Step 1: Input
- User provides secret message
- Uploads cover image
- Selects encryption method
- Enters encryption key

### Step 2: Processing
- Message encrypted with chosen cipher
- Verification marker added
- Encrypted text converted to binary

### Step 3: Embedding
- LSB algorithm modifies image pixels
- Changes invisible to human eye
- Message hidden in image data

### Step 4: Output
- Download stego-image (PNG)
- Looks identical to original
- Contains hidden encrypted message

---

## How It Works: Decryption

### Step 1: Upload
- User uploads stego-image
- Selects decryption method
- Enters decryption key

### Step 2: Extraction
- LSB algorithm reads pixel data
- Extracts hidden binary message
- Converts to encrypted text

### Step 3: Verification
- System checks for verification marker
- **Wrong key?** Error message displayed
- **Correct key?** Proceed to decryption

### Step 4: Decryption & Display
- Decrypt using selected cipher
- Remove verification marker
- Display original message

---

## LSB Steganography Explained

### How LSB Works

**Original Pixel RGB Values:**
```
Red:   11010110 (214)
Green: 10101011 (171)
Blue:  11001100 (204)
```

**Modified with Hidden Bit (1):**
```
Red:   11010111 (215) ← Last bit changed
Green: 10101011 (171) ← Unchanged
Blue:  11001100 (204) ← Unchanged
```

**Result:** Color change imperceptible to human eye!

---

## Security Features

### Input Validation
- Text sanitization (max 10,000 chars)
- Key length limits (max 1,000 chars)
- File type whitelist (png, jpg, jpeg, bmp, gif)
- Image verification

### XSS Protection
- Frontend uses `textContent` instead of `innerHTML`
- No raw HTML injection possible
- Safe message display

### Key Verification
- Embedded verification marker
- Wrong key detection
- Prevents incorrect decryption attempts

### Image Constraints
- Max dimensions: 4096 x 4096 pixels
- Automatic resizing for security
- PNG output for lossless quality

---

## Technical Stack

### Backend
- **Python 3.9+**
- **Flask** - Web framework
- **Pillow** - Image processing
- **NumPy** - Array operations
- **PyCryptodome** - AES encryption

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with glassmorphism
- **JavaScript (ES6)** - Client logic
- **Fetch API** - Async communication

### Security
- Input sanitization
- File validation
- XSS prevention
- HTTPS recommended for production

---

## User Interface

### Modern Design
- **Glassmorphism theme**
- Dark mode with green accents
- Responsive layout
- Smooth animations

### Two-Panel Layout
1. **Left Panel:** Encryption & Hiding
2. **Right Panel:** Extraction & Decryption

### User-Friendly
- Dynamic key placeholders
- Real-time validation
- Clear error messages
- Loading indicators

---

## Use Cases

### 1. Secure Communication
- Send confidential messages
- Business communications
- Personal privacy

### 2. Digital Watermarking
- Protect intellectual property
- Embed copyright information
- Track image distribution

### 3. Educational Purposes
- Learn cryptography concepts
- Understand steganography
- Cybersecurity training

### 4. Data Exfiltration Prevention Testing
- Security audits
- Penetration testing
- DLP (Data Loss Prevention) validation

---

## CIA Triad Implementation

### Confidentiality ✓
- AES-256 encryption
- Multiple cipher options
- Key-based access control

### Integrity ✓
- Verification markers
- Error detection
- Data validation

### Availability ✓
- Web-based service
- No installation required
- Cross-platform compatibility

---

## Performance & Limitations

### Capacity
- Depends on image size
- Larger images = more capacity
- Example: 1024x1024 RGB = ~393,000 characters

### Speed
- Encryption: Near instant
- Embedding: < 1 second (typical image)
- Extraction: < 1 second

### Limitations
- Message must fit in image
- PNG format required for output
- Browser-based (no offline mode)

---

## Security Best Practices

### For Users
✓ Use strong, unique keys  
✓ Choose AES-256 for sensitive data  
✓ Keep keys secret and secure  
✓ Use HTTPS in production  
✓ Delete original images after embedding

### For Deployment
✓ Enable HTTPS/TLS  
✓ Implement rate limiting  
✓ Use environment variables for secrets  
✓ Regular security audits  
✓ Keep dependencies updated

---

## Future Enhancements

### Planned Features
1. **Batch Processing** - Multiple images at once
2. **Message Compression** - Fit more data
3. **QR Code Integration** - Easy key sharing
4. **Capacity Calculator** - Check before embedding
5. **Multi-layer Encryption** - Stack multiple ciphers
6. **Drag & Drop** - Modern file upload
7. **Password Strength Meter** - Help users choose strong keys
8. **Export Settings** - Save preferences

---

## Demo Workflow

### Example: Hiding "Top Secret Project"

1. **Type message:** "Top Secret Project"
2. **Upload image:** `vacation.jpg`
3. **Select:** AES-256
4. **Enter key:** `MyS3cur3P@ssw0rd!`
5. **Click:** Encrypt & Generate
6. **Download:** `stego_secure.png`

### To Recover:
1. **Upload:** `stego_secure.png`
2. **Select:** AES-256
3. **Enter key:** `MyS3cur3P@ssw0rd!`
4. **Click:** Extract Message
5. **See:** "Top Secret Project" ✓

---

## Comparison with Competitors

| Feature | StegoSafe | OpenStego | Steghide |
|---------|-----------|-----------|----------|
| Web-based | ✅ | ❌ | ❌ |
| Multiple Ciphers | ✅ (8) | ❌ | ❌ |
| AES-256 | ✅ | ❌ | ✅ |
| Modern UI | ✅ | ❌ | N/A |
| Key Verification | ✅ | ❌ | ❌ |
| XSS Protection | ✅ | N/A | N/A |
| No Installation | ✅ | ❌ | ❌ |

---

## Technical Implementation Highlights

### Key Code Components

1. **Encryption Engine** - 8 cipher implementations
2. **LSB Algorithm** - Binary data embedding
3. **Security Layer** - Input validation & sanitization
4. **Flask Routes** - `/encrypt_hide`, `/decrypt_extract`
5. **Frontend Logic** - Async form handling with fetch API

### Code Quality
- Well-documented functions
- Error handling throughout
- Security-first design
- Modular architecture

---

## Statistics

### Code Metrics
- **Total Lines:** ~500 lines of Python
- **Security Functions:** 3 validation functions
- **Cipher Implementations:** 8 algorithms
- **File Types Supported:** 5 image formats
- **Max Message Length:** 10,000 characters
- **Max Image Dimension:** 4096 x 4096 pixels

---

## Conclusion

### Why StegoSafe?

✅ **Easy to Use** - No technical expertise required  
✅ **Secure** - Military-grade encryption available  
✅ **Versatile** - 8 encryption methods  
✅ **Modern** - Beautiful, responsive UI  
✅ **Accessible** - Browser-based, no installation  
✅ **Safe** - Comprehensive security measures

### Perfect For:
- Cybersecurity students
- Privacy-conscious users
- Security professionals
- Educational institutions

---

## Contact & Credits

**Designed by:** OPH/K  
**Technology:** Python, Flask, JavaScript  
**License:** Educational/Research Use  
**Year:** 2025

### Learn More
- View source code
- Read documentation
- Try demo online

---

## Thank You!

### Questions?

**StegoSafe**  
*Secure. Simple. Stealthy.*

---
