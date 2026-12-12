import {
  api, busy, categoryPicker, categoriesRule, channelsRule, emailRule, filterRules,
  formStatus, linkEmailDelivery, readSettings, validator,
} from 'app';

const form = document.getElementById('subscribeForm');
const fields = document.getElementById('subscribe');
const email = form.elements.email;
const submit = form.querySelector('button[type="submit"]');
const picker = categoryPicker(document.getElementById('categoriesField'));
const status = formStatus(form);
const done = document.getElementById('done');
const telegram = document.getElementById('doneTelegram');

linkEmailDelivery(form);
const validate = validator([categoriesRule(picker), ...filterRules(form), channelsRule(form), emailRule(email)]);

// Examples are local illustrations. No entered terms or email addresses go into them.
const title = document.getElementById('exampleTitle');
const reason = document.getElementById('exampleReason');
const defaultTitle = title.textContent;
const defaultReason = reason.textContent;
const titles = new Map([
  ['تصميم، فيديو وصوتيات', defaultTitle],
  ['ذكاء اصطناعي وتعلم الآلة', 'تدريب نموذج لتصنيف تقييمات العملاء'],
  ['برمجة، تطوير المواقع والتطبيقات', 'تطوير صفحة الطلبات لمتجر قهوة'],
  ['كتابة، تحرير، ترجمة ولغات', 'كتابة دليل لتحضير القهوة في المنزل'],
  ['تسويق إلكتروني ومبيعات', 'إعداد حملة تسويقية لمحمصة قهوة'],
  ['أعمال وخدمات استشارية', 'دراسة جدوى لافتتاح مقهى صغير'],
  ['هندسة، عمارة وتصميم داخلي', 'تصميم داخلي لمقهى يطل على البحر'],
  ['تدريب وتعليم عن بعد', 'إعداد دورة لتدريب فريق خدمة العملاء'],
  ['دعم، مساعدة وإدخال بيانات', 'إدخال بيانات المنتجات لمتجر قهوة'],
]);
const exampleSwitch = document.getElementById('switchExample');
const switchLabel = exampleSwitch.querySelector('span');
const showClientLabel = switchLabel.textContent;
let clientExample = false;

function showProject() {
  const category = picker.names().at(-1);
  document.getElementById('continue').hidden = !category;
  if (clientExample) {
    title.textContent = 'مشروع جديد من متجر البن';
    reason.textContent = reason.dataset.client;
  } else if (category) {
    title.textContent = titles.get(category) ?? 'مشروع جديد في مجالك';
    reason.textContent = reason.dataset.template.replace('{name}', () => category);
  } else {
    title.textContent = defaultTitle;
    reason.textContent = defaultReason;
  }
  document.getElementById('clientNote').hidden = !clientExample;
  document.getElementById('followHint').hidden = !clientExample;
  switchLabel.textContent = clientExample ? 'ارجع إلى مثال التصنيف' : showClientLabel;
  showDelivery();
  showFilterNote();
}

function showDelivery() {
  const { receive_email, receive_telegram, email_delivery } = form.elements;
  const channels = [];
  if (receive_email.checked) {
    if (clientExample && email_delivery.value !== 'instant') channels.push('البريد دون انتظار الملخّص');
    else if (email_delivery.value === 'daily') channels.push('ملخّص بالبريد يوميًا في 9 صباحًا بتوقيت القاهرة');
    else if (email_delivery.value === 'hourly') channels.push('ملخّص بالبريد كل ساعة');
    else channels.push('البريد عند توفّر مشاريع');
  }
  if (receive_telegram.checked) channels.push('تيليجرام بعد الربط');
  document.getElementById('exampleDelivery').textContent = channels.join('، و') || 'اختر طريقة لاستلام التنبيهات.';
}

const filters = form.querySelector('.filters');
function showFilterNote() {
  document.getElementById('filterNote').hidden = clientExample || !Number(filters.dataset.active);
}

exampleSwitch.addEventListener('click', () => {
  clientExample = !clientExample;
  showProject();
});
picker.field.addEventListener('catalog', showProject);
picker.field.addEventListener('change', () => {
  clientExample = false;
  showProject();
});
filters.addEventListener('input', showFilterNote);
form.querySelector('#channelsField').addEventListener('change', showDelivery);
form.querySelector('[data-email-delivery]').addEventListener('change', showDelivery);
showProject();

function showDone(data) {
  // Only a new account can receive an early chat link. Otherwise the inbox
  // determines whether this is confirmation or access to an existing account.
  document.getElementById('doneEmail').textContent = data.email;
  document.getElementById('repeatHint').hidden = Boolean(data.telegram_link);
  document.getElementById('earlyLink').hidden = !data.telegram_link;
  if (data.telegram_link) telegram.href = data.telegram_link;
  form.hidden = true;
  done.hidden = false;
  document.getElementById('doneTitle').focus();
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (fields.disabled) return;
  status.clear();
  if (!validate()) return;

  const body = { email: email.value.trim(), category_ids: picker.selected(), ...readSettings(form) };
  fields.disabled = true;
  busy(submit, true, 'جارٍ طلب الاشتراك…');
  try {
    showDone(await api('/subscribe', { method: 'POST', body }));
  } catch (error) {
    status.error(error.message);
  } finally {
    busy(submit, false);
    fields.disabled = false;
  }
});

document.getElementById('changeEmail').addEventListener('click', () => {
  done.hidden = true;
  telegram.removeAttribute('href');
  form.hidden = false;
  email.focus();
  email.select();
});

fields.disabled = false;
document.getElementById('startup').hidden = true;
