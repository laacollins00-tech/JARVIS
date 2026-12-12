'use strict';
// An origin-scoped session, not a cookie shared by every loopback port.
(() => {
  const key = 'jarvis-operator-session';
  const nativeFetch = window.fetch.bind(window);
  const lock = () => {
    sessionStorage.removeItem(key);
    location.replace('/login');
  };
  window.fetch = async (input, init = {}) => {
    const url = new URL(input instanceof Request ? input.url : input, location.href);
    if (url.origin !== location.origin ||
        !/^\/(?:api|evidence|implementation)\//.test(url.pathname)) {
      return nativeFetch(input, init);
    }
    const headers = new Headers(init.headers || (input instanceof Request ? input.headers : undefined));
    const token = sessionStorage.getItem(key);
    if (token) headers.set('Authorization', 'Bearer ' + token);
    const response = await nativeFetch(input, {...init, headers, redirect:'error', cache:'no-store'});
    if (response.status === 401) lock();
    return response;
  };
  document.addEventListener('click', async event => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    if (target.closest('#pj-operator-logout, #operator-logout')) {
      try {
        const state = await window.fetch('/api/state');
        if (!state.ok) return;
        const csrf = (await state.json()).chat.csrf;
        const response = await window.fetch('/api/operator/logout', {
          method:'POST', headers:{'Content-Type':'application/json','X-Jarvis-Token':csrf},
          body:'{}'
        });
        if (response.ok) lock();
      } catch (_) { alert('Sign-out not confirmed. Close JARVIS or retry.'); }
      return;
    }
    const link = target.closest('a[href]');
    if (!link) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || !/^\/(?:evidence|implementation)\//.test(url.pathname)) return;
    event.preventDefault();
    // Runtime evidence must be fetched with authentication, never navigated to
    // with credentials in a URL. Download as a non-executable text artifact.
    try {
      const response = await window.fetch(url.href);
      if (!response.ok) throw Error('Evidence unavailable');
      const data = await response.blob();
      const file = new Blob([data], {type:'text/plain;charset=utf-8'});
      const objectUrl = URL.createObjectURL(file);
      const download = document.createElement('a');
      download.href = objectUrl;
      download.download = decodeURIComponent(url.pathname.split('/').pop()).replace(/[^A-Za-z0-9_.-]/g,'_') + '.txt';
      document.body.append(download);
      download.click();
      download.remove();
      setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
    } catch (_) { alert('Evidence download unavailable.'); }
  });
})();
