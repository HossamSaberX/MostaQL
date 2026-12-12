// Saved delivery status and the editable form have different lifetimes.
import {
  api, busy, categoryPicker, categoriesRule, channelsRule, clearFieldError, fillSettings,
  filterRules, formStatus, linkEmailDelivery, readSettings, say, showFieldError, validator,
} from 'app';

const $ = (id) => document.getElementById(id);
const token = $('prefs').dataset.token;
const tokenPath = encodeURIComponent(token);
const preferencesPath = `/preferences/${tokenPath}`;
const form = $('settingsForm');
const picker = categoryPicker($('categoriesField'));
const status = formStatus(form);
const syncDelivery = linkEmailDelivery(form);
const categoryRule = categoriesRule(picker);
const validate = validator([
  channelsRule(form),
  { control: picker.field, check: () => keepCategories() ? '' : categoryRule.check() },
  ...filterRules(form),
]);
const clientForm = $('clientForm');
const clientUrl = $('clientUrl');
const clientLabel = $('clientLabel');
let saved;
let clients = [];
let savingClient = false;

// Omitting category_ids preserves the subscription when the catalogue is down.
function keepCategories() {
  return !!picker.problem() && !!saved?.category_ids.length
    && picker.selected().sort((a, b) => a - b).join() === saved.category_ids.join();
}

function draft() {
  return { ...readSettings(form), category_ids: picker.selected().sort((a, b) => a - b) };
}

function changedSince(data) {
  // A half-typed number has an empty value but must not be lost on a refresh.
  return [...form.querySelectorAll('input[type=number]')].some((input) => input.validity.badInput)
    || Object.entries(draft()).some(([key, value]) => key === 'category_ids'
      ? value.join() !== data.category_ids.join()
      : value !== data[key]);
}

function updateDraftStatus() {
  const dirty = changedSince(saved);
  $('draftNotice').hidden = !dirty;
  const hints = [];
  if (dirty) hints.push('لديك تغييرات لم تُحفظ.');
  if (saved.unsubscribed) hints.push('الحفظ لا يستأنف التنبيهات المتوقفة.');
  if (form.elements.receive_email.checked && !saved.verified) hints.push('يحتاج البريد إلى تأكيد.');
  if (form.elements.receive_telegram.checked && !saved.telegram_linked) hints.push('يحتاج تيليجرام إلى ربط.');
  $('saveHint').textContent = hints.join(' ');
  $('saveHint').hidden = !hints.length;
}

function onEdit(event) {
  if (!saved || event.target.type === 'search') return;
  status.clear();
  updateDraftStatus();
}
form.addEventListener('input', onEdit);
form.addEventListener('change', onEdit);

function channelState(selected, connected, missing) {
  if (!selected) return 'غير مختار';
  if (!connected) return missing;
  return saved.unsubscribed ? 'متوقّف مؤقتًا' : 'مفعّل';
}

function showSaved(data, replaceDraft = false, baseline = saved) {
  if (replaceDraft) {
    fillSettings(form, data);
    picker.set(data.category_ids);
  } else {
    // Preserve switches changed since submission. Resume and bot actions
    // instead compare against the saved state from before the action.
    for (const name of ['receive_email', 'receive_telegram']) {
      if (form.elements[name].checked === baseline[name]) form.elements[name].checked = data[name];
    }
  }
  saved = data;
  syncDelivery();
  updateDraftStatus();

  const emailReady = data.receive_email && data.verified;
  const telegramReady = data.receive_telegram && data.telegram_linked;
  const state = data.unsubscribed ? 'paused' : emailReady || telegramReady ? 'active' : 'pending';
  $('prefsEmail').textContent = data.email;
  $('statusText').textContent = {
    active: 'التنبيهات مفعّلة',
    paused: 'كل التنبيهات متوقفة',
    pending: 'لا توجد طريقة استلام جاهزة',
  }[state];
  for (const icon of $('statusBadge').querySelectorAll('[data-state]')) icon.hidden = icon.dataset.state !== state;
  $('sentThisWeek').textContent = data.sent_this_week_text;
  $('emailState').textContent = channelState(data.receive_email, data.verified, 'بانتظار التأكيد');
  $('telegramState').textContent = channelState(data.receive_telegram, data.telegram_linked, 'بانتظار الربط');
  $('linkShortcut').hidden = !data.receive_telegram || !data.telegram_link;
  $('verifyHint').hidden = data.verified;
  $('resumeSection').hidden = !data.unsubscribed;
  $('resumeHint').textContent = !data.receive_email && !telegramReady
    ? 'عند الاستئناف سنختار البريد تلقائيًا لأن تيليجرام غير جاهز.'
    : 'عند الاستئناف نستخدم اختياراتك المحفوظة.';
  $('stopSection').hidden = data.unsubscribed;
  $('telegramLinked').hidden = !data.telegram_linked;
  $('telegramNotLinked').hidden = data.telegram_linked || !data.telegram_link;
  $('telegramUnavailable').hidden = data.telegram_linked || !!data.telegram_link;
  if (data.telegram_link) $('telegramLink').href = data.telegram_link;
  else $('telegramLink').removeAttribute('href');
  $('clientsPaused').hidden = !data.unsubscribed;
  for (const input of clientForm.elements) input.disabled = data.unsubscribed;
  $('clientSave').disabled = data.unsubscribed || savingClient;
}

async function load() {
  const retry = !$('prefsRetry').hidden;
  $('prefsRetry').hidden = true;
  $('prefsLoading').hidden = false;
  $('prefsLoadError').textContent = '';
  try {
    const data = await api(preferencesPath);
    showSaved(data, true);
    clients = data.followed_clients;
    renderClients();
    $('prefsBody').hidden = $('prefsNav').hidden = false;
    if (retry) $('statusBadge').focus();
  } catch (error) {
    $('prefsLoadError').textContent = error.message;
    $('prefsRetry').hidden = false;
    if (retry) $('retryLoad').focus();
  } finally {
    $('prefsLoading').hidden = true;
  }
}

// A preferences response can issue a new single-use Telegram link. Serialize
// actions so an older response can't replace the latest one or its status.
const actions = ['saveSettings', 'resumeButton', 'stopButton', 'telegramUnlink', 'telegramRefresh'].map($);
async function accountAction(button, label, request, result, failure) {
  if (button.disabled) return;
  for (const action of actions) action.disabled = true;
  busy(button, true, label);
  for (const id of ['accountError', 'accountMessage', 'telegramError', 'telegramMessage']) say($(id), '');
  status.clear();
  try {
    result(await request());
  } catch (error) {
    failure(error.message);
  } finally {
    busy(button, false);
    for (const action of actions) action.disabled = false;
  }
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  status.clear();
  if (!validate()) return;
  const submitted = draft();
  const body = { token, ...submitted };
  if (keepCategories()) delete body.category_ids;
  accountAction($('saveSettings'), 'جارٍ الحفظ…',
    () => api('/preferences', { method: 'POST', body }),
    (data) => {
      const editedDuringSave = changedSince(submitted);
      showSaved(data, !editedDuringSave, submitted);
      if (!editedDuringSave) status.success(data.message);
    }, status.error);
});

function setPaused(pause) {
  const path = pause ? 'unsubscribe' : 'resubscribe';
  const button = pause ? $('stopButton') : $('resumeButton');
  accountAction(button, pause ? 'جارٍ الإيقاف…' : 'جارٍ الاستئناف…',
    () => api(`/${path}/${tokenPath}`, { method: 'POST' }),
    (data) => {
      showSaved(data);
      $('statusBadge').focus();
      say($('accountMessage'), data.message);
    }, (message) => say($('accountError'), message));
}

$('resumeButton').addEventListener('click', () => setPaused(false));
const dialog = $('stopDialog');
$('stopButton').addEventListener('click', () => dialog.showModal());
dialog.addEventListener('close', () => {
  const choice = dialog.returnValue;
  dialog.returnValue = '';
  if (choice === 'stop') setPaused(true);
});

function updateTelegram(unlink) {
  const button = unlink ? $('telegramUnlink') : $('telegramRefresh');
  accountAction(button, unlink ? 'جارٍ الفصل…' : 'جارٍ التحقق…',
    () => unlink ? api('/preferences/telegram/unlink', { method: 'POST', body: { token } }) : api(preferencesPath),
    (data) => {
      showSaved(data);
      $('telegramHeading').focus();
      if (unlink) say($('telegramMessage'), data.message);
      else if (data.telegram_linked) say($('telegramMessage'), 'تيليجرام مرتبط بحسابك.');
      else if (data.telegram_link) say($('telegramError'), 'لم يكتمل الربط. افتح الرابط الجديد أعلاه واضغط «بدء» في المحادثة.');
    }, (message) => say($('telegramError'), message));
}
$('telegramUnlink').addEventListener('click', () => updateTelegram(true));
$('telegramRefresh').addEventListener('click', () => updateTelegram(false));

// Client edits take effect immediately and never submit the settings form.
function renderClients() {
  $('clientList').replaceChildren(...clients.map((client) => {
    const item = document.createElement('li');
    const name = client.label || client.profile_url;
    const link = document.createElement('a');
    if (/^https?:\/\//i.test(client.profile_url)) link.href = client.profile_url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.dir = 'auto';
    link.textContent = name;
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'button button--danger';
    remove.textContent = 'أوقف المتابعة';
    remove.setAttribute('aria-label', `أوقف متابعة ${name}`);
    const error = document.createElement('p');
    error.className = 'form-error';
    error.setAttribute('role', 'alert');
    remove.addEventListener('click', () => removeClient(client.id, remove, error));
    item.append(link, remove, error);
    return item;
  }));
  $('clientEmpty').hidden = clients.length > 0;
}

clientForm.addEventListener('input', () => {
  clearFieldError(clientUrl);
  say($('clientAddError'), '');
  say($('clientStatus'), '');
});

function clientBusy(button, on, label) {
  savingClient = on;
  busy(button, on, label);
  $('clientSave').disabled = on || saved.unsubscribed;
  for (const remove of $('clientList').querySelectorAll('button')) remove.disabled = on;
  clientUrl.readOnly = clientLabel.readOnly = on;
  if (on) {
    say($('clientStatus'), '');
    say($('clientAddError'), '');
  }
}

clientForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = $('clientSave');
  if (button.disabled) return;
  const url = clientUrl.value.trim();
  if (url.length < 8) {
    showFieldError(clientUrl, 'الصق رابط ملف العميل كاملًا من مستقل.');
    clientUrl.focus();
    return;
  }
  clientBusy(button, true, 'جارٍ الحفظ…');
  try {
    const { client } = await api('/preferences/clients', {
      method: 'POST', body: { token, profile_url: url, label: clientLabel.value.trim() || null },
    });
    const index = clients.findIndex((item) => item.id === client.id);
    if (index < 0) clients.unshift(client);
    else clients[index] = client;
    renderClients();
    clientForm.reset();
    clientUrl.focus();
    say($('clientStatus'), index < 0 ? 'أضفنا العميل إلى قائمة المتابعة.' : 'حفظنا التعديل على اسم العميل.');
  } catch (error) {
    say($('clientAddError'), error.message);
  } finally {
    clientBusy(button, false);
  }
});

async function removeClient(id, button, errorLine) {
  clientBusy(button, true, 'جارٍ الإيقاف…');
  say(errorLine, '');
  try {
    const data = await api(`/preferences/clients/${id}?token=${tokenPath}`, { method: 'DELETE' });
    const index = clients.findIndex((client) => client.id === id);
    clients.splice(index, 1);
    renderClients();
    const links = $('clientList').querySelectorAll('a');
    (links[index] || links[index - 1] || $('clientsHeading')).focus();
    say($('clientStatus'), data.message);
  } catch (error) {
    say(errorLine, error.message);
  } finally {
    clientBusy(button, false);
  }
}

$('prefsInit').hidden = true;
$('retryLoad').addEventListener('click', load);
load();
