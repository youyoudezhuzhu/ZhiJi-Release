'use strict';
const el = id => document.getElementById(id);
let account = null;
let busy = false;

async function api(action, data) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 18000);
  try {
    const response = await fetch('https://license.yiling.win/api/web/zhiji/' + action, {
      credentials: 'include', cache: 'no-store', signal: controller.signal,
      ...(data ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) } : {}),
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw result;
    return result;
  } finally {
    clearTimeout(timer);
  }
}

function identify(current) {
  account = current;
  el('login').hidden = Boolean(current);
  el('identity').hidden = !current;
  el('username').textContent = current?.username || current?.email || current?.short_id || '';
  el('help').textContent = current ? '管理账号' : '注册或找回密码';
  el('password').value = '';
  el('password').type = 'password';
  el('show').textContent = '显示';
}

function lock(active, label) {
  busy = active;
  for (const id of ['switch', 'submit', 'show']) el(id).disabled = active;
  for (const id of ['identifier', 'password']) el(id).disabled = active || Boolean(account);
  el('submit').textContent = active ? label : account ? '免费领取 30 天' : '登录并免费领取';
}

function finish(result) {
  el('claim').hidden = true;
  el('result').hidden = false;
  el('result').querySelector('h2').textContent = result.ok ? '领取成功' : '这个账号已领取过';
  if (result.valid_until) {
    const time = new Date(result.valid_until).toLocaleString('zh-CN', {
      year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false,
    });
    el('expiry').textContent = (result.ok ? '会员有效期至 ' : '领取时的到期时间为 ') + time;
  }
  el('result').focus();
}

el('show').onclick = () => {
  const visible = el('password').type === 'text';
  el('password').type = visible ? 'password' : 'text';
  el('show').textContent = visible ? '显示' : '隐藏';
};

el('switch').onclick = async () => {
  if (busy) return;
  lock(true, '正在退出…');
  el('message').textContent = '';
  try {
    await api('logout', {});
    identify(null);
  } catch {
    el('message').textContent = '退出失败，请检查网络后重试。';
  } finally {
    lock(false);
    if (!account) el('identifier').focus();
  }
};

el('claim').onsubmit = async event => {
  event.preventDefault();
  if (busy) return;
  lock(true, '正在领取…');
  el('message').textContent = '';
  try {
    await api('freeplus');
    if (!account) {
      const result = await api('login', { identifier: el('identifier').value.trim(), password: el('password').value });
      identify(result.account);
    }
    finish(await api('freeplus', { account_id: account.account_id }));
  } catch (error) {
    if (error?.code === 'ALREADY_CLAIMED') return finish(error);
    if (['SESSION_INVALID', 'ACCOUNT_CHANGED'].includes(error?.code)) {
      identify(null);
      el('message').textContent = '请确认已允许 Cookie，然后重新登录。';
    } else {
      el('message').textContent = error?.error || '暂时无法确认结果，请检查网络后重试。重复提交不会重复领取。';
    }
  } finally {
    lock(false);
  }
};

async function init() {
  if (window.self !== window.top) {
    el('message').textContent = '请直接打开织记官网领取。';
    return;
  }
  lock(true, '正在连接…');
  try {
    const result = await api('me');
    identify(result.account);
  } catch (error) {
    if (error?.code !== 'SESSION_INVALID') el('message').textContent = '暂时无法读取登录状态，请重新登录。';
  } finally {
    lock(false);
  }
}
init();
