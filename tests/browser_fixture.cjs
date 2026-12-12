'use strict';
// Synthetic test runtime only. Never touch the owner's checkout runtime.
const {spawn} = require('node:child_process');
const fixturePassword = 'synthetic browser fixture passphrase';

function fixture(port) {
  const url = 'http://127.0.0.1:' + port;
  const server = spawn(process.env.JARVIS_TEST_PYTHON || 'python', ['-c', [
    'from tempfile import TemporaryDirectory',
    'from pathlib import Path',
    'from shutil import copyfile',
    'from jarvis.dashboard import Dashboard, LocalDashboardServer, Handler, ROOT',
    'with TemporaryDirectory() as directory:',
    '    root = Path(directory)',
    '    copyfile(ROOT / "project_status.json", root / "project_status.json")',
    '    server = LocalDashboardServer(("127.0.0.1", ' + port + '), Handler)',
    '    server.app = Dashboard(root, persistent=False)',
    '    server.app.operator_sessions.enroll("' + fixturePassword + '")',
    '    print("SYNTHETIC_BROWSER_FIXTURE_READY", flush=True)',
    '    try: server.serve_forever()',
    '    finally: server.server_close()'
  ].join('\n')], {cwd:process.cwd(),stdio:['ignore','pipe','pipe'],
                   env:{...process.env,PYTHONUNBUFFERED:'1'}});
  let stderr = '', stdout = '';
  server.stderr.on('data', value => { stderr += String(value); });
  const ready = new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('Synthetic fixture startup timed out')), 20000);
    server.stdout.on('data', value => {
      stdout += String(value);
      if (stdout.includes('SYNTHETIC_BROWSER_FIXTURE_READY')) {
        clearTimeout(timer);
        resolve();
      }
    });
    server.once('error', error => { clearTimeout(timer); reject(error); });
    server.once('exit', () => { clearTimeout(timer); reject(Error('Fixture exited: ' + stderr.slice(-1200))); });
  });
  async function login(page) {
    await page.goto(url + '/login', {waitUntil:'domcontentloaded'});
    await page.locator('#operator-password').fill(fixturePassword);
    await page.locator('#operator-login button').click();
    await page.waitForURL(url + '/');
  }
  return {url,server,ready,login};
}

module.exports = {fixture};
