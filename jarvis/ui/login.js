'use strict';
const form = document.getElementById('operator-login');
const password = document.getElementById('operator-password');
const status = document.getElementById('operator-status');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = form.querySelector('button');
  button.disabled = true;
  try {
    const response = await fetch('/api/operator/login', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({password: password.value}), cache: 'no-store'
    });
    if (response.ok) {
      const result = await response.json();
      if (result.authenticated !== true || typeof result.token !== 'string'
          || !/^[A-Za-z0-9_-]{43}$/.test(result.token)) throw Error('Invalid session');
      sessionStorage.setItem('jarvis-operator-session', result.token);
      location.replace('/');
      return;
    }
    status.textContent = 'Sign-in unavailable. Check enrollment and passphrase, or wait after repeated attempts.';
  } catch (_) { status.textContent = 'Local dashboard unavailable.'; }
  finally { password.value = ''; button.disabled = false; }
});
