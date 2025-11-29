
import app
import sys

def log(msg):
    with open("test_results.txt", "a") as f:
        f.write(msg + "\n")
    print(msg)

def test_cipher(name, encrypt_func, decrypt_func, text, key, expected_decrypted=None):
    log(f"Testing {name}...")
    try:
        # Encrypt
        if name == 'AES':
            encrypted = app.aes_encrypt(key, text)
        else:
            encrypted = encrypt_func(text, key, mode='encrypt')
        
        if str(encrypted).startswith("Error"):
            log(f"  [FAIL] Encryption returned error: {encrypted}")
            return False

        # Decrypt
        if name == 'AES':
            decrypted = app.aes_decrypt(key, encrypted)
        else:
            decrypted = decrypt_func(encrypted, key, mode='decrypt')
            
        if str(decrypted).startswith("Error"):
            log(f"  [FAIL] Decryption returned error: {decrypted}")
            return False

        # Compare
        if expected_decrypted:
            target = expected_decrypted
        else:
            target = text

        if decrypted == target:
            log(f"  [PASS] {text} -> {encrypted} -> {decrypted}")
            return True
        else:
            log(f"  [FAIL] Mismatch!")
            log(f"    Original: {target}")
            log(f"    Decrypted: {decrypted}")
            return False
            
    except Exception as e:
        log(f"  [FAIL] Exception: {e}")
        import traceback
        log(traceback.format_exc())
        return False

with open("test_results.txt", "w") as f:
    f.write("=== STARTING CIPHER AUDIT ===\n")

# 1. Caesar
test_cipher("Caesar", app.caesar_cipher, app.caesar_cipher, "Hello World", "1")

# 2. Substitution
sub_key = "QWERTYUIOPASDFGHJKLZXCVBNM"
test_cipher("Substitution", app.substitution_cipher, app.substitution_cipher, "Hello World", sub_key)

# 3. Vigenere
test_cipher("Vigenere", app.vigenere_cipher, app.vigenere_cipher, "Hello World", "KEY")

# 4. Affine
test_cipher("Affine", app.affine_cipher, app.affine_cipher, "Hello World", "5,8")

# 5. Transposition
test_cipher("Transposition", app.transposition_cipher, app.transposition_cipher, "Hello World", "5")

# 6. Playfair
pf_simple = "HELLOWORLD"
test_cipher("Playfair", app.playfair_cipher, app.playfair_cipher, pf_simple, "KEYWORD")

# 7. Hill
hill_key = "3:GYBNQKURP" 
hill_text = "ACT" 
test_cipher("Hill", app.hill_cipher, app.hill_cipher, hill_text, hill_key, expected_decrypted="ACT")

# 8. AES
test_cipher("AES", None, None, "Secret Message", "password123")

log("=== AUDIT COMPLETE ===")
