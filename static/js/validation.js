// Client-side form validation

document.addEventListener('DOMContentLoaded', () => {
    // 1. Password Matching Validation for Registration Form
    const registerForm = document.querySelector('.register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', (e) => {
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password');
            
            if (confirmPassword && password !== confirmPassword.value) {
                e.preventDefault();
                showError(confirmPassword, "Passwords do not match!");
            }
        });
    }

    // 2. Checkout Card Number Formatter
    const cardNumberInput = document.getElementById('card_number');
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\D/g, '');
            // Limit to 16 digits
            value = value.substring(0, 16);
            // Group by 4s
            let formatted = value.match(/.{1,4}/g)?.join(' ') || value;
            e.target.value = formatted;
        });
    }
});

function showError(inputElement, message) {
    // Remove existing errors if any
    const existingError = inputElement.parentElement.querySelector('.validation-error-msg');
    if (existingError) {
        existingError.remove();
    }
    
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'validation-error-msg';
    errorDiv.style.color = 'var(--accent-red)';
    errorDiv.style.fontSize = '0.85rem';
    errorDiv.style.marginTop = '0.25rem';
    errorDiv.innerText = message;
    
    inputElement.parentElement.appendChild(errorDiv);
    inputElement.style.borderColor = 'var(--accent-red)';
    
    inputElement.addEventListener('input', function resetBorder() {
        inputElement.style.borderColor = 'var(--glass-border)';
        errorDiv.remove();
        inputElement.removeEventListener('input', resetBorder);
    });
}
