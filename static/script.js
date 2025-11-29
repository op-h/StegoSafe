document.addEventListener('DOMContentLoaded', () => {
    updateKeyPlaceholder();
    updateDecKeyPlaceholder();
});

function updateKeyPlaceholder() {
    const method = document.getElementById('encMethod').value;
    const input = document.getElementById('keyInput');
    
    const placeholders = {
        'caesar': "Enter shift (1-25)",
        'substitution': "Enter 26 unique letters (e.g., ZYXWVUTSRQPONMLKJIHGFEDCBA)",
        'vigenere': "Enter keyword (letters only)",
        'affine': "Enter 'a,b' (e.g., 5,8)",
        'transposition': "Enter number of columns (e.g., 5)",
        'playfair': "Enter keyword (e.g., MONARCHY)",
        'hill': "Enter 'size:letters' (e.g., 2:HILL or 3:GYBNQKURP)",
        'aes': "Enter password/passphrase"
    };
    
    input.placeholder = placeholders[method] || "Enter Key";
}

function updateDecKeyPlaceholder() {
    const method = document.getElementById('decMethod').value;
    const input = document.getElementById('decKeyInput');
    
    const placeholders = {
        'caesar': "Enter shift (same as encryption)",
        'substitution': "Enter 26 unique letters (same as encryption)",
        'vigenere': "Enter keyword (same as encryption)",
        'affine': "Enter 'a,b' (same as encryption)",
        'transposition': "Enter number of columns (same as encryption)",
        'playfair': "Enter keyword (same as encryption)",
        'hill': "Enter 'size:letters' (same as encryption)",
        'aes': "Enter password (same as encryption)"
    };
    
    input.placeholder = placeholders[method] || "Enter Key";
}

async function decrypt() {
    const form = document.getElementById('decryptForm');
    const formData = new FormData(form);
    const resultDiv = document.getElementById('result');
    const btn = document.querySelector('#decryptForm button');
    
    // UI Feedback
    btn.disabled = true;
    btn.innerText = "Processing...";
    resultDiv.textContent = "Decrypting and extracting... Please wait.";
    resultDiv.style.opacity = "0.5";
    
    try {
        const res = await fetch('/decrypt_extract', { method: 'POST', body: formData });
        const data = await res.json();
        
        resultDiv.style.opacity = "1";
        
        if (data.message && data.message.startsWith("Error")) {
            // Clear and create error message safely
            resultDiv.textContent = '';
            const errorSpan = document.createElement('span');
            errorSpan.style.color = '#ff4444';
            errorSpan.textContent = data.message;
            resultDiv.appendChild(errorSpan);
        } else {
            // Clear and create success message safely
            resultDiv.textContent = '';
            
            const labelDiv = document.createElement('div');
            labelDiv.className = 'message-label';
            labelDiv.textContent = 'Recovered Message:';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            contentDiv.textContent = data.message; // Safe - uses textContent
            
            resultDiv.appendChild(labelDiv);
            resultDiv.appendChild(contentDiv);
        }
    } catch (e) {
        resultDiv.textContent = '';
        const errorSpan = document.createElement('span');
        errorSpan.style.color = '#ff4444';
        errorSpan.textContent = 'System Error: ' + e.message;
        resultDiv.appendChild(errorSpan);
    } finally {
        btn.disabled = false;
        btn.innerText = "Extract Message";
    }
}
