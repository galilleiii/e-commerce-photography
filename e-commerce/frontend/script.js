const API_URL = 'http://localhost:5000/api';

// Email/Password Login
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const messageDiv = document.getElementById('message');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    // Disable button during request
    submitBtn.disabled = true;
    submitBtn.textContent = 'LOGGING IN...';
    
    try {
        const response = await fetch(${API_URL}/auth/login, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (data.success) {
            messageDiv.className = 'success';
            messageDiv.textContent = data.message || 'Login successful!';
            
            // Store token and user data
            localStorage.setItem('token', data.data.token);
            localStorage.setItem('user', JSON.stringify(data.data.user));
            
            // Redirect to dashboard after 1 second
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 1000);
        } else {
            messageDiv.className = 'error';
            messageDiv.textContent = data.error || 'Login failed';
            submitBtn.disabled = false;
            submitBtn.textContent = 'LOGIN';
        }
    } catch (error) {
        messageDiv.className = 'error';
        messageDiv.textContent = 'Connection error. Please try again.';
        submitBtn.disabled = false;
        submitBtn.textContent = 'LOGIN';
    }
});

// Google Sign-In Callback
function handleGoogleLogin(response) {
    const messageDiv = document.getElementById('message');
    
    fetch(${API_URL}/auth/google, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            id_token: response.credential
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            messageDiv.className = 'success';
            messageDiv.textContent = data.message || 'Login successful!';
            
            // Store token and user data
            localStorage.setItem('token', data.data.token);
            localStorage.setItem('user', JSON.stringify(data.data.user));
            
            // Redirect to dashboard
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 1000);
        } else {
            messageDiv.className = 'error';
            messageDiv.textContent = data.error || 'Google login failed';
        }
    })
    .catch(error => {
        messageDiv.className = 'error';
        messageDiv.textContent = 'Google login error. Please try again.';
    });
}

// Check if already logged in
if (localStorage.getItem('token')) {
    window.location.href = 'dashboard.html';
}
signup.html (New file for registration)
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RLICKS - Sign Up</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <div class="logo-section">
            <div class="logo">
                <span class="logo-r">R</span>
                <span class="logo-text">CLICKS</span>
            </div>
        </div>
        
        <div class="login-card">
            <h2>CREATE ACCOUNT</h2>
            <form id="signupForm">
                <input type="text" id="name" placeholder="Full Name" required>
                <input type="email" id="email" placeholder="Email" required>
                <input type="password" id="password" placeholder="Password (min 6 characters)" required>
                <input type="password" id="confirm_password" placeholder="Confirm Password" required>
                <button type="submit" class="login-btn">SIGN UP</button>
            </form>
            
            <div id="message"></div>
            
            <p class="signup-link">
                Already have an account? <a href="index.html">Log in</a>
            </p>
        </div>
    </div>
    <script>
        const API_URL = 'http://localhost:5000/api';

        document.getElementById('signupForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            const confirm_password = document.getElementById('confirm_password').value;
            const messageDiv = document.getElementById('message');
            const submitBtn = e.target.querySelector('button[type="submit"]');
            
            if (password !== confirm_password) {
                messageDiv.className = 'error';
                messageDiv.textContent = 'Passwords do not match';
                return;
            }
            
            submitBtn.disabled = true;
            submitBtn.textContent = 'CREATING ACCOUNT...';
            
            try {
                const response = await fetch(${API_URL}/auth/signup, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ name, email, password, confirm_password })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    messageDiv.className = 'success';
                    messageDiv.textContent = data.message || 'Account created successfully!';
                    
                    localStorage.setItem('token', data.data.token);
                    localStorage.setItem('user', JSON.stringify(data.data.user));
                    
                    setTimeout(() => {
                        window.location.href = 'dashboard.html';
                    }, 1000);
                } else {
                    messageDiv.className = 'error';
                    messageDiv.textContent = data.error || 'Signup failed';
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'SIGN UP';
                }
            } catch (error) {
                messageDiv.className = 'error';
                messageDiv.textContent = 'Connection error. Please try again.';
                submitBtn.disabled = false;
                submitBtn.textContent = 'SIGN UP';
            }
        });
    </script>
</body>
</html>