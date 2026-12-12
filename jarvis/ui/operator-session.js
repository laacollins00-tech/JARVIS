'use strict';
// A 401 from the local API means the owner session is absent or expired.
// No token is available to JavaScript; the browser sends the HttpOnly cookie.
(() => {
  const nativeFetch = window.fetch.bind(window);
  window.fetch = async (...args) => {
    const response = await nativeFetch(...args);
    if (response.status === 401 && new URL(response.url, location.href).origin === location.origin) {
      location.replace('/login');
    }
    return response;
  };
  document.addEventListener('click', async event => {
    if (!event.target.closest('#pj-operator-logout, #operator-logout')) return;
    try {
      const state = await window.fetch('/api/state', {cache:'no-store'});
      if (!state.ok) return;
      const csrf = (await state.json()).chat.csrf;
      const response = await window.fetch('/api/operator/logout', {
        method:'POST', headers:{'Content-Type':'application/json','X-Jarvis-Token':csrf},
        body:'{}'
      });
      if (response.ok) location.replace('/login');
    } catch (_) { alert('Sign-out not confirmed. Close JARVIS or retry.'); }
  });
})();
