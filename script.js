// Tab switching
document.getElementById('tab-login').onclick = function() {
  document.getElementById('login-form').classList.remove('hidden');
  document.getElementById('register-form').classList.add('hidden');
  document.getElementById('tab-login').classList.add('active');
  document.getElementById('tab-register').classList.remove('active');
  clearAllErrors();
};

document.getElementById('tab-register').onclick = function() {
  document.getElementById('register-form').classList.remove('hidden');
  document.getElementById('login-form').classList.add('hidden');
  document.getElementById('tab-register').classList.add('active');
  document.getElementById('tab-login').classList.remove('active');
  clearAllErrors();
};

// Login submit
document.getElementById('login-form').onsubmit = function(e) {
  e.preventDefault();
  clearAllErrors();

  var email = document.getElementById('login-email').value.trim();
  var password = document.getElementById('login-password').value;
  var valid = true;

  if (!email) {
    showError('login-email', 'login-email-err', 'Email is required.');
    valid = false;
  } else if (!isValidEmail(email)) {
    showError('login-email', 'login-email-err', 'Enter a valid email.');
    valid = false;
  }

  if (!password) {
    showError('login-password', 'login-password-err', 'Password is required.');
    valid = false;
  }

  if (valid) {
    document.getElementById('login-success').classList.remove('hidden');
    document.getElementById('login-form').reset();
  }
};

// Register submit
document.getElementById('register-form').onsubmit = function(e) {
  e.preventDefault();
  clearAllErrors();

  var name = document.getElementById('reg-name').value.trim();
  var email = document.getElementById('reg-email').value.trim();
  var password = document.getElementById('reg-password').value;
  var confirm = document.getElementById('reg-confirm').value;
  var valid = true;

  if (!name) {
    showError('reg-name', 'reg-name-err', 'Full name is required.');
    valid = false;
  }

  if (!email) {
    showError('reg-email', 'reg-email-err', 'Email is required.');
    valid = false;
  } else if (!isValidEmail(email)) {
    showError('reg-email', 'reg-email-err', 'Enter a valid email.');
    valid = false;
  }

  if (!password) {
    showError('reg-password', 'reg-password-err', 'Password is required.');
    valid = false;
  } else if (password.length < 8) {
    showError('reg-password', 'reg-password-err', 'Password must be at least 8 characters.');
    valid = false;
  }

  if (!confirm) {
    showError('reg-confirm', 'reg-confirm-err', 'Please confirm your password.');
    valid = false;
  } else if (confirm !== password) {
    showError('reg-confirm', 'reg-confirm-err', 'Passwords do not match.');
    valid = false;
  }

  if (valid) {
    document.getElementById('register-success').classList.remove('hidden');
    document.getElementById('register-form').reset();
  }
};

// Helpers
function showError(inputId, errId, message) {
  document.getElementById(inputId).classList.add('invalid');
  document.getElementById(errId).textContent = message;
}

function clearAllErrors() {
  document.querySelectorAll('input').forEach(function(i) { i.classList.remove('invalid'); });
  document.querySelectorAll('.error').forEach(function(e) { e.textContent = ''; });
  document.querySelectorAll('.success').forEach(function(s) { s.classList.add('hidden'); });
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}