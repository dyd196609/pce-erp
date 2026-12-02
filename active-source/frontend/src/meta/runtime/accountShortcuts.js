import verifiedBookmarkNames from './verifiedBookmarkNames.json' with { type: 'json' }
import { openProcessNodeInNewTab } from '../process/processNodeNavigation.js'
import { TAB_AUTH_TOKEN_KEY, TAB_AUTH_IDENTITY_KEY, TAB_AUTH_EPOCH_KEY } from './tabAuthenticationContext.js'

export const ACCOUNT_SHORTCUT_PAGE = Object.freeze({
  route: '/account-shortcuts', title: '快捷登录账户', pageCode: 'account-shortcuts',
})
export const ACCOUNT_SHORTCUT_KEY = 'pce_account_shortcut_names_v1'
const scopedPrefix = 'pce_account_shortcut_v2:'
const defaults = [
  { username: 'pce_emp_comp001_0002', label: '岳战勇' },
  { username: 'admin', label: 'admin' },
]

function positiveId(value) {
  if (typeof value !== 'string' && typeof value !== 'number') return null
  const text = String(value)
  const id = Number(text)
  return /^[1-9][0-9]*$/.test(text) && Number.isSafeInteger(id) ? id : null
}

export function normalizeAccountShortcut(value) {
  const username = typeof value?.username === 'string' ? value.username.trim() : ''
  if (!/^[\p{L}\p{N}_.@+-]{1,150}$/u.test(username)) return null
  const userId = positiveId(value.userId)
  const companyId = positiveId(value.companyId)
  const label = String(value.label || username).trim().slice(0, 150) || username
  return { username, label: userId ? label : verifiedBookmarkNames[username] || label,
    ...(companyId ? { companyId } : {}), ...(userId && companyId ? { userId } : {}),
    identitySource: userId && companyId ? 'authenticated-profile' : value.identitySource === 'authenticated-profile' ? 'authenticated-profile' : 'account-bookmark' }
}

export function readLegacyAccountShortcuts(storage = globalThis.localStorage) {
  try {
    const saved = JSON.parse(storage?.getItem(ACCOUNT_SHORTCUT_KEY) || '[]')
    return Array.isArray(saved) ? saved.map(row => normalizeAccountShortcut({
      username: row?.username, label: row?.label, identitySource: row?.identitySource,
    })).filter(Boolean) : []
  } catch { return [] }
}

export function readAccountShortcuts(storage = globalThis.localStorage, company = null) {
  const companyId = positiveId(company)
  const scoped = []
  try {
    for (let index = 0; index < (storage?.length || 0); index += 1) {
      const key = storage.key(index)
      if (!key?.startsWith(scopedPrefix)) continue
      const row = normalizeAccountShortcut(JSON.parse(storage.getItem(key) || 'null'))
      if (row && (!companyId || row.companyId === companyId)) scoped.push(row)
    }
  } catch { /* existing legacy shortcuts remain available */ }
  const rows = new Map()
  const anonymous = companyId ? [] : [...defaults.map(normalizeAccountShortcut), ...readLegacyAccountShortcuts(storage)]
  for (const row of [...anonymous, ...scoped.filter(row => !row.userId), ...scoped.filter(row => row.userId)]) {
    // Unscoped and manual entries are resolved in favour of the verified identity.
    if (row.userId) {
      for (const [key, saved] of rows) {
        if (saved.companyId === row.companyId && saved.userId === row.userId) rows.delete(key)
      }
    }
    rows.set(row.username, row)
  }
  return [...rows.values()].sort((left, right) => left.label.localeCompare(right.label, 'zh-CN')
    || left.username.localeCompare(right.username))
}

export function rememberAccountShortcut(value, storage = globalThis.localStorage) {
  const row = normalizeAccountShortcut(value)
  if (!row) throw new Error('请输入有效登录账号。')
  if (row.companyId) {
    const key = row.userId ? row.userId : 'manual:' + row.username
    const storageKey = scopedPrefix + row.companyId + ':' + key
    const saved = JSON.stringify(row)
    // Independent records prevent two successful logins from replacing each other.
    if (storage?.getItem(storageKey) !== saved) storage?.setItem(storageKey, saved)
    return readAccountShortcuts(storage, row.companyId)
  }
  const rows = readLegacyAccountShortcuts(storage).filter(item => item.username !== row.username)
  storage?.setItem(ACCOUNT_SHORTCUT_KEY, JSON.stringify([row, ...rows]))
  return readAccountShortcuts(storage)
}

export function rememberAuthenticatedShortcut(user, storage = globalThis.localStorage) {
  const userId = positiveId(user?.id ?? user?.userId ?? user?.identity?.userId)
  const companyId = positiveId(user?.company_id ?? user?.companyId ?? user?.organization?.id)
  if (!userId || !companyId) return null
  return rememberAccountShortcut({
    userId, companyId, username: user.username ?? user.identity?.username,
    label: user.real_name ?? user.realName ?? user.identity?.realName,
  }, storage)
}

export function isAccountShortcutStorageEvent(event) {
  return !event.key || event.key === ACCOUNT_SHORTCUT_KEY || event.key.startsWith(scopedPrefix)
}

export function accountLoginLocation(account = '') {
  const row = normalizeAccountShortcut(typeof account === 'string' ? { username: account } : account)
  const query = { redirect: '/process-center' }
  if (row) query.username = row.username
  if (row?.companyId) query.companyId = row.companyId
  if (row?.userId) query.accountId = row.userId
  return { path: '/system-login', query }
}

export function bookmarkLoginTarget(query) {
  return normalizeAccountShortcut({ username: query.username, companyId: query.companyId, userId: query.accountId })
}

export function loginRequestCredentials(target, nativeUsername, password) {
  return { username: target?.username ?? nativeUsername.trim(), password,
    ...(target?.companyId ? { expectedAccount: { companyId: target.companyId, ...(target.userId ? { userId: target.userId } : {}) } } : {}) }
}
export function openUnauthenticatedAccountTab(location, router, browserWindow = globalThis.window) {
  const href = router.resolve(location).href
  const tab = browserWindow.open('about:blank', '_blank')
  if (!tab) return { opened: false, reason: '浏览器未能打开新页签，请允许当前站点弹出窗口。' }
  try {
    for (const key of [TAB_AUTH_TOKEN_KEY, TAB_AUTH_IDENTITY_KEY, TAB_AUTH_EPOCH_KEY]) tab.sessionStorage.removeItem(key)
    tab.opener = null
    tab.location.replace(href)
    return { opened: true }
  } catch {
    tab.close()
    return { opened: false, reason: '新页签隔离未完成，请重试。' }
  }
}
export async function openCurrentAccountTab(targetPath, router, browserWindow = globalThis.window) {
  const result = openProcessNodeInNewTab({ pageCode: ACCOUNT_SHORTCUT_PAGE.pageCode, pageUrl: targetPath, allowNewTab: true }, router, browserWindow)
  return result.handoffPromise ? await result.handoffPromise : result
}
