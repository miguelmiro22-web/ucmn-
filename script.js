//PAGE NAVIGATION
function showPage(page) {
  document.getElementById('page-home').classList.add('hidden');
  document.getElementById('page-login').classList.add('hidden');
  document.getElementById('page-register').classList.add('hidden');
  document.getElementById('page-' + page).classList.remove('hidden');
  window.scrollTo(0, 0);
}

//LOGIN FORM
document.getElementById('login-form').onsubmit = function(e) {
  e.preventDefault();
  clearErrors('login');

  var email    = document.getElementById('login-email').value.trim();
  var password = document.getElementById('login-password').value;
  var valid    = true;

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

//REGISTER FORM
document.getElementById('register-form').onsubmit = function(e) {
  e.preventDefault();
  clearErrors('register');

  var idNumber    = document.getElementById('reg-id').value.trim();
  var lastname    = document.getElementById('reg-lastname').value.trim();
  var firstname   = document.getElementById('reg-firstname').value.trim();
  var courselevel = document.getElementById('reg-courselevel').value.trim();
  var email       = document.getElementById('reg-email').value.trim();
  var address     = document.getElementById('reg-address').value.trim();
  var password    = document.getElementById('reg-password').value;
  var confirm     = document.getElementById('reg-confirm').value;
  var valid       = true;

  if (!idNumber) {
    showError('reg-id', 'reg-id-err', 'ID Number is required.');
    valid = false;
  }

  if (!lastname) {
    showError('reg-lastname', 'reg-lastname-err', 'Last name is required.');
    valid = false;
  }

  if (!firstname) {
    showError('reg-firstname', 'reg-firstname-err', 'First name is required.');
    valid = false;
  }

  if (!courselevel) {
    showError('reg-courselevel', 'reg-courselevel-err', 'Course level is required.');
    valid = false;
  }

  if (!email) {
    showError('reg-email', 'reg-email-err', 'Email is required.');
    valid = false;
  } else if (!isValidEmail(email)) {
    showError('reg-email', 'reg-email-err', 'Enter a valid email.');
    valid = false;
  }

  if (!address) {
    showError('reg-address', 'reg-address-err', 'Address is required.');
    valid = false;
  }

  if (!password) {
    showError('reg-password', 'reg-password-err', 'Password is required.');
    valid = false;
  } else if (password.length < 8) {
    showError('reg-password', 'reg-password-err', 'At least 8 characters.');
    valid = false;
  }

  if (!confirm) {
    showError('reg-confirm', 'reg-confirm-err', 'Please repeat your password.');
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

//HELPERS
function showError(inputId, errId, message) {
  document.getElementById(inputId).classList.add('invalid');
  document.getElementById(errId).textContent = message;
}

function clearErrors(formType) {
  var prefix = formType === 'login' ? '#page-login' : '#page-register';
  document.querySelectorAll(prefix + ' input, ' + prefix + ' select').forEach(function(i) {
    i.classList.remove('invalid');
  });
  document.querySelectorAll(prefix + ' .error').forEach(function(e) {
    e.textContent = '';
  });
  document.querySelectorAll(prefix + ' .success').forEach(function(s) {
    s.classList.add('hidden');
  });
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}