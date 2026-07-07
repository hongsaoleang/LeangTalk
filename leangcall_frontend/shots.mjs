import { chromium, request } from 'playwright';
import { mkdirSync, statSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const DIR = join(dirname(fileURLToPath(import.meta.url)), 'shots');
mkdirSync(DIR, { recursive: true });

const API = 'https://127.0.0.1:8000';
const BASE = 'https://127.0.0.1:5173';
const req = await request.newContext({ ignoreHTTPSErrors: true });
const login = await req.post(`${API}/api/auth/login/`, { data: { username: 'leang', password: 'leang30122006' } });
const { access } = await login.json();
if (!access) throw new Error('login failed');

const browser = await chromium.launch({ headless: true, args: ['--ignore-certificate-errors'] });
const ctx = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width: 390, height: 844 } });
await ctx.addInitScript((t) => {
  localStorage.setItem('access_token', t);
  localStorage.setItem('refresh_token', 'stub');
  localStorage.setItem('leangtalk_theme', 'dark');
}, access);
const page = await ctx.newPage();
page.on('pageerror', e => console.log('PAGEERR', e.message));

const shots = [
  ['/', 'home'],
  ['/rooms', 'rooms'],
  ['/messages', 'messages'],
  ['/friends', 'friends'],
  ['/profile', 'profile'],
  ['/search', 'search'],
  ['/friend-requests', 'requests'],
  ['/call-history', 'calls'],
  ['/manage-users', 'manage'],
];
for (const [p, name] of shots) {
  try {
    await page.goto(`${BASE}${p}`, { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForTimeout(2000);
    const f = join(DIR, `${name}.png`);
    await page.screenshot({ path: f });
    console.log('shot', name, statSync(f).size);
  } catch (e) { console.log('FAIL', name, e.message.slice(0, 150)); }
}

const ctx2 = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width: 390, height: 844 } });
const p2 = await ctx2.newPage();
for (const [p, name] of [['/login', 'login'], ['/register', 'register']]) {
  await p2.goto(`${BASE}${p}`, { waitUntil: 'domcontentloaded', timeout: 25000 });
  await p2.waitForTimeout(1500);
  const f = join(DIR, `${name}.png`);
  await p2.screenshot({ path: f });
  console.log('shot', name, statSync(f).size);
}
await browser.close();