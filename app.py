import os
import io
import base64
import math
from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image
import numpy as np
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import openai

app = Flask(__name__)

# --- CONFIGURATION ---
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE" 
openai.api_key = OPENAI_API_KEY

# --- SECURITY & VALIDATION ---
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}
MAX_MESSAGE_LENGTH = 10000  # Prevent extremely large messages
MAX_KEY_LENGTH = 1000  # Prevent extremely large keys

def sanitize_input(text, max_length=MAX_MESSAGE_LENGTH):
    """Sanitize and validate text input"""
    if not isinstance(text, str):
        return ""
    # Limit length
    text = text[:max_length]
    # Remove null bytes and other control characters
    text = ''.join(char for char in text if char.isprintable() or char in '\n\r\t')
    return text

def validate_encryption_method(method):
    """Validate encryption method selection"""
    valid_methods = ['caesar', 'substitution', 'vigenere', 'affine', 
                     'transposition', 'playfair', 'hill', 'aes']
    return method in valid_methods

def validate_image_file(file):
    """Validate uploaded image file"""
    if not file:
        return False, "No file provided"
    
    # Check if file has a filename
    if file.filename == '':
        return False, "No file selected"
    
    # Check file extension
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    
    # Try to open as image to validate it's actually an image
    try:
        img = Image.open(file)
        img.verify()
        file.seek(0)  # Reset file pointer after verification
        return True, "Valid"
    except Exception as e:
        return False, "Invalid image file"


# --- CRYPTOGRAPHY ENGINE ---

def caesar_cipher(text, shift, mode='encrypt'):
    result = ""
    try:
        shift = int(shift) % 26
    except:
        return "Error: Key must be an integer"
        
    if mode == 'decrypt':
        shift = -shift
        
    for char in text:
        if char.isalpha():
            start = ord('A') if char.isupper() else ord('a')
            result += chr((ord(char) - start + shift) % 26 + start)
        else:
            result += char
    return result

def substitution_cipher(text, key, mode='encrypt'):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    key = key.upper()
    # Validate key: must be 26 unique letters
    if len(set(key)) != 26 or len(key) != 26 or not key.isalpha():
        return "Error: Key must be 26 unique letters"
    
    mapping = {}
    if mode == 'encrypt':
        for i, char in enumerate(alphabet):
            mapping[char] = key[i]
            mapping[char.lower()] = key[i].lower()
    else:
        for i, char in enumerate(key):
            mapping[char] = alphabet[i]
            mapping[char.lower()] = alphabet[i].lower()
            
    return "".join([mapping.get(c, c) for c in text])

def vigenere_cipher(text, key, mode='encrypt'):
    result = []
    key_index = 0
    key = key.upper()
    if not key.isalpha():
        return "Error: Key must be letters only"
        
    for char in text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('A')
            if mode == 'decrypt':
                shift = -shift
            
            start = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - start + shift) % 26 + start))
            key_index += 1
        else:
            result.append(char)
    return "".join(result)

def affine_cipher(text, key, mode='encrypt'):
    # Key format: "a,b" e.g., "5,8"
    try:
        a, b = map(int, key.split(','))
    except:
        return "Error: Key must be 'a,b' (integers)"
        
    if math.gcd(a, 26) != 1:
        return "Error: 'a' must be coprime to 26"
        
    result = ""
    if mode == 'encrypt':
        for char in text:
            if char.isalpha():
                start = ord('A') if char.isupper() else ord('a')
                x = ord(char) - start
                result += chr(((a * x + b) % 26) + start)
            else:
                result += char
    else:
        # Find modular inverse of a
        a_inv = pow(a, -1, 26)
        for char in text:
            if char.isalpha():
                start = ord('A') if char.isupper() else ord('a')
                y = ord(char) - start
                result += chr((a_inv * (y - b)) % 26 + start)
            else:
                result += char
    return result

def transposition_cipher(text, key, mode='encrypt'):
    # Columnar Transposition - key is number of columns
    try:
        num_cols = int(key)
        if num_cols < 2:
            return "Error: Number of columns must be at least 2"
        if num_cols > len(text):
            return "Error: Number of columns cannot exceed message length"
    except ValueError:
        return "Error: Key must be a positive integer (number of columns)"
        
    if mode == 'encrypt':
        ciphertext = [''] * num_cols
        for col in range(num_cols):
            pointer = col
            while pointer < len(text):
                ciphertext[col] += text[pointer]
                pointer += num_cols
        return ''.join(ciphertext)
    else:
        num_rows = math.ceil(len(text) / num_cols)
        num_shaded = (num_cols * num_rows) - len(text)
        plaintext = [''] * num_rows
        col = 0
        row = 0
        for symbol in text:
            plaintext[row] += symbol
            row += 1
            if (row == num_rows) or (row == num_rows - 1 and col >= num_cols - num_shaded):
                row = 0
                col += 1
        return ''.join(plaintext)

def playfair_cipher(text, key, mode='encrypt'):
    # Playfair cipher with proper decryption handling
    if not key or not key.strip():
        return "Error: Key cannot be empty"
    
    key = key.upper().replace('J', 'I')
    matrix = []
    seen = set()
    for char in key + "ABCDEFGHIKLMNOPQRSTUVWXYZ":
        if char not in seen and char.isalpha():
            seen.add(char)
            matrix.append(char)
            
    def get_pos(char):
        idx = matrix.index(char)
        return idx // 5, idx % 5
    
    if mode == 'encrypt':
        text = text.upper().replace('J', 'I')
        # Prepare text (pairs)
        prepared = ""
        i = 0
        while i < len(text):
            if not text[i].isalpha():
                i += 1
                continue
            a = text[i]
            b = ''
            if i + 1 < len(text):
                j = i + 1
                while j < len(text) and not text[j].isalpha():
                    j += 1
                if j < len(text):
                    b = text[j].replace('J', 'I')
                    if a == b:
                        b = 'X'
                        i += 1
                    else:
                        i = j + 1
                else:
                    b = 'X'
                    i += 1
            else:
                b = 'X'
                i += 1
            prepared += a + b
        
        result = ""
        for i in range(0, len(prepared), 2):
            r1, c1 = get_pos(prepared[i])
            r2, c2 = get_pos(prepared[i+1])
            
            if r1 == r2: # Same row
                result += matrix[r1 * 5 + (c1 + 1) % 5]
                result += matrix[r2 * 5 + (c2 + 1) % 5]
            elif c1 == c2: # Same col
                result += matrix[((r1 + 1) % 5) * 5 + c1]
                result += matrix[((r2 + 1) % 5) * 5 + c2]
            else: # Rectangle
                result += matrix[r1 * 5 + c2]
                result += matrix[r2 * 5 + c1]
        return result
    else:
        # Decryption mode
        text = text.upper().replace('J', 'I')
        # Extract only alpha characters
        clean_text = ''.join([c for c in text if c.isalpha()])
        
        result = ""
        for i in range(0, len(clean_text), 2):
            if i + 1 >= len(clean_text):
                break
            r1, c1 = get_pos(clean_text[i])
            r2, c2 = get_pos(clean_text[i+1])
            
            if r1 == r2: # Same row
                result += matrix[r1 * 5 + (c1 - 1) % 5]
                result += matrix[r2 * 5 + (c2 - 1) % 5]
            elif c1 == c2: # Same col
                result += matrix[((r1 - 1) % 5) * 5 + c1]
                result += matrix[((r2 - 1) % 5) * 5 + c2]
            else: # Rectangle
                result += matrix[r1 * 5 + c2]
                result += matrix[r2 * 5 + c1]
        return result

def hill_cipher(text, key, mode='encrypt'):
    # Hill Cipher with flexible matrix size (2x2, 3x3, 4x4, etc.)
    # Key format: "n:letters" where n is matrix size and letters are the matrix elements
    # Example: "2:HILL" for 2x2, "3:GYBNQKURP" for 3x3
    
    key = key.strip()
    if ':' in key:
        parts = key.split(':', 1)
        try:
            n = int(parts[0])
            letters = parts[1].upper()
        except (ValueError, IndexError):
            return "Error: Key format must be 'size:letters' (e.g., '2:HILL' or '3:GYBNQKURP')"
    else:
        # Try to infer size from key length (assume square matrix)
        letters = key.upper()
        n = int(math.sqrt(len(letters)))
        if n * n != len(letters):
            return f"Error: Key must be format 'n:letters' or have perfect square length. Got {len(letters)} letters."
    
    if n < 2:
        return "Error: Matrix size must be at least 2x2"
    
    if len(letters) != n * n or not letters.isalpha():
        return f"Error: For {n}x{n} matrix, key must have exactly {n*n} letters"
    
    # Build matrix
    k_matrix = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(n):
            k_matrix[i][j] = ord(letters[i * n + j]) - 65
    
    # Check invertibility
    det = int(np.round(np.linalg.det(k_matrix))) % 26
    if math.gcd(det, 26) != 1:
        return f"Error: Matrix not invertible mod 26 (det={det}). Try different letters."
    
    # Process text
    text = "".join([c.upper() for c in text if c.isalpha()])
    # Pad if necessary
    while len(text) % n != 0:
        text += 'X'
    
    result = ""
    if mode == 'encrypt':
        for i in range(0, len(text), n):
            block = text[i:i+n]
            vec = np.array([[ord(c) - 65] for c in block])
            res = np.dot(k_matrix, vec) % 26
            result += ''.join([chr(int(res[j][0]) + 65) for j in range(n)])
    else:
        # Calculate inverse matrix
        det_inv = pow(det, -1, 26)
        
        # Calculate adjugate matrix (matrix of cofactors transposed)
        cofactors = np.zeros((n, n), dtype=int)
        for i in range(n):
            for j in range(n):
                minor = np.delete(np.delete(k_matrix, i, axis=0), j, axis=1)
                # Use round() to handle floating point imperfections from det()
                minor_det = int(round(np.linalg.det(minor)))
                cofactors[i][j] = ((-1) ** (i + j)) * minor_det
        
        adj_matrix = cofactors.T
        # Ensure modulo operations are correct for negative numbers
        inv_matrix = (det_inv * adj_matrix) % 26
        
        for i in range(0, len(text), n):
            block = text[i:i+n]
            vec = np.array([[ord(c) - 65] for c in block])
            res = np.dot(inv_matrix, vec) % 26
            result += ''.join([chr(int(round(res[j][0])) + 65) for j in range(n)])
    
    return result

def aes_encrypt(key, plaintext):
    key_bytes = key.ljust(32)[:32].encode('utf-8')
    cipher = AES.new(key_bytes, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(plaintext.encode('utf-8'), AES.block_size))
    return (cipher.iv + ct_bytes).hex()

def aes_decrypt(key, ciphertext_hex):
    try:
        key_bytes = key.ljust(32)[:32].encode('utf-8')
        raw_data = bytes.fromhex(ciphertext_hex)
        iv = raw_data[:16]
        ct = raw_data[16:]
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv)
        pt = unpad(cipher.decrypt(ct), AES.block_size)
        return pt.decode('utf-8')
    except Exception as e:
        return f"Error: Decryption failed. ({str(e)})"

# --- STEGANOGRAPHY ENGINE (LSB) ---

def text_to_bits(text):
    bits = []
    for char in text:
        bin_val = bin(ord(char))[2:].rjust(8, '0')
        bits.extend([int(b) for b in bin_val])
    return bits

def bits_to_text(bits):
    chars = []
    for b in range(0, len(bits), 8):
        byte = bits[b:b+8]
        if len(byte) < 8: break
        chars.append(chr(int(''.join(map(str, byte)), 2)))
    return "".join(chars)

def embed_data(image, secret_data):
    secret_data += "*****EOF*****"
    bits = text_to_bits(secret_data)
    img_data = np.array(image)
    if len(bits) > img_data.size:
        raise ValueError("Message too long for this image!")
    flat_img = img_data.flatten()
    for i in range(len(bits)):
        flat_img[i] = (flat_img[i] & 254) | bits[i]
    new_img_data = flat_img.reshape(img_data.shape)
    return Image.fromarray(new_img_data.astype('uint8'))

def extract_data(image):
    img_data = np.array(image)
    flat_img = img_data.flatten()
    bits = []
    for pixel_val in flat_img:
        bits.append(pixel_val & 1)
    full_text = bits_to_text(bits)
    if "*****EOF*****" in full_text:
        return full_text.split("*****EOF*****")[0]
    else:
        return "No hidden message found."

# --- IMAGE IN IMAGE STEGANOGRAPHY ---

def embed_image_in_image(cover_image, secret_image):
    # Resize secret image to be small enough (e.g., 200x200 max)
    secret_image.thumbnail((200, 200))
    
    # Convert secret image to bytes
    img_byte_arr = io.BytesIO()
    secret_image.save(img_byte_arr, format='PNG')
    secret_bytes = img_byte_arr.getvalue()
    
    # Encode bytes to base64 string to treat it as "text" payload
    # This simplifies the logic by reusing the text embedding
    secret_b64 = base64.b64encode(secret_bytes).decode('utf-8')
    
    # Add a special prefix to identify it as an image payload
    payload = "IMG_PAYLOAD:" + secret_b64
    
    return embed_data(cover_image, payload)

def extract_image_from_image(stego_image):
    extracted_payload = extract_data(stego_image)
    
    if extracted_payload.startswith("IMG_PAYLOAD:"):
        b64_data = extracted_payload.split("IMG_PAYLOAD:")[1]
        image_data = base64.b64decode(b64_data)
        return Image.open(io.BytesIO(image_data)), "image"
    else:
        return extracted_payload, "text"

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encrypt_hide', methods=['POST'])
def encrypt_hide():
    try:
        # Validate and sanitize inputs
        msg = sanitize_input(request.form.get('message', ''), MAX_MESSAGE_LENGTH)
        enc_method = request.form.get('method', '')
        key = sanitize_input(request.form.get('key', ''), MAX_KEY_LENGTH)
        
        # Validate message
        if not msg:
            return render_template('error.html', error_message="Message is required."), 400
        
        # Validate encryption method
        if not validate_encryption_method(enc_method):
            return render_template('error.html', error_message="Invalid encryption method."), 400
        
        # Validate key
        if not key:
            return render_template('error.html', error_message="Encryption key is required."), 400
        
        # 1. Encrypt Text with verification marker
        # Use alpha-only marker for Playfair and Hill (they strip non-alpha)
        if enc_method in ['playfair', 'hill']:
            VERIFICATION_MARKER = "STEGOSAFE"  # No colon for alpha-only ciphers
        else:
            VERIFICATION_MARKER = "STEGOSAFE:"
        
        msg_with_marker = VERIFICATION_MARKER + msg
        
        if enc_method == 'caesar': encrypted_msg = caesar_cipher(msg_with_marker, key)
        elif enc_method == 'substitution': encrypted_msg = substitution_cipher(msg_with_marker, key)
        elif enc_method == 'vigenere': encrypted_msg = vigenere_cipher(msg_with_marker, key)
        elif enc_method == 'affine': encrypted_msg = affine_cipher(msg_with_marker, key)
        elif enc_method == 'transposition': encrypted_msg = transposition_cipher(msg_with_marker, key)
        elif enc_method == 'playfair': encrypted_msg = playfair_cipher(msg_with_marker, key)
        elif enc_method == 'hill': encrypted_msg = hill_cipher(msg_with_marker, key)
        elif enc_method == 'aes': encrypted_msg = aes_encrypt(key, msg_with_marker)
        else: encrypted_msg = msg_with_marker
        
        # Check for encryption errors
        if encrypted_msg.startswith("Error"):
            return render_template('error.html', error_message=encrypted_msg), 400

        # 2. Validate and get the uploaded image
        image_file = request.files.get('secret_image')
        is_valid, validation_msg = validate_image_file(image_file)
        if not is_valid:
            return render_template('error.html', error_message=validation_msg), 400
            
        image = Image.open(image_file).convert('RGB')
        
        # Constrain image size for security (max 4096x4096)
        max_dimension = 4096
        if image.width > max_dimension or image.height > max_dimension:
            image.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
        
        # 3. Embed encrypted text directly into the image
        stego_image = embed_data(image, encrypted_msg)
        
        # 4. Return the stego image with optimized compression
        img_io = io.BytesIO()
        # Use PNG with maximum compression (optimize=True, compress_level=9)
        stego_image.save(img_io, 'PNG', optimize=True, compress_level=9)
        img_io.seek(0)
        
        return send_file(img_io, mimetype='image/png', as_attachment=True, download_name='stego_secure.png')

    except Exception as e:
        return render_template('error.html', error_message=f"System error: {str(e)}"), 500

@app.route('/decrypt_extract', methods=['POST'])
def decrypt_extract():
    try:
        # Validate encryption method
        enc_method = request.form.get('method', '')
        if not validate_encryption_method(enc_method):
            return jsonify({"message": "Error: Invalid encryption method."}), 400
        
        # Validate and sanitize key
        key = sanitize_input(request.form.get('key', ''), MAX_KEY_LENGTH)
        if not key:
            return jsonify({"message": "Error: Decryption key is required."}), 400
        
        # Validate image file
        file = request.files.get('file')
        is_valid, validation_msg = validate_image_file(file)
        if not is_valid:
            return jsonify({"message": f"Error: {validation_msg}"}), 400
        
        image = Image.open(file).convert('RGB')
        
        # 1. Extract encrypted text from image
        extracted_text = extract_data(image)
        
        # Validate extracted text
        if not extracted_text or extracted_text == "No hidden message found.":
            return jsonify({"message": "Error: No hidden message found in this image."})
        
        # 2. Decrypt Text
        # Use appropriate verification marker based on cipher type
        if enc_method in ['playfair', 'hill']:
            VERIFICATION_MARKER = "STEGOSAFE"  # No colon for alpha-only ciphers
        else:
            VERIFICATION_MARKER = "STEGOSAFE:"
        
        final_msg = ""
        
        if enc_method == 'caesar': final_msg = caesar_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'substitution': final_msg = substitution_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'vigenere': final_msg = vigenere_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'affine': final_msg = affine_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'transposition': final_msg = transposition_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'playfair': final_msg = playfair_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'hill': final_msg = hill_cipher(extracted_text, key, 'decrypt')
        elif enc_method == 'aes': final_msg = aes_decrypt(key, extracted_text)
        else: final_msg = extracted_text
        
        # Verify the key is correct by checking for the marker
        if not final_msg.startswith(VERIFICATION_MARKER):
            return jsonify({"message": "Error: Wrong decryption key or method. Please check your key and try again."})
        
        # Remove the verification marker
        final_msg = final_msg[len(VERIFICATION_MARKER):]
        
        # Sanitize output for display
        final_msg = sanitize_input(final_msg, MAX_MESSAGE_LENGTH)
            
        return jsonify({"message": final_msg})
        
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
