// Keep the response identical for registered and unregistered addresses.
import { api, busy, emailRule, formStatus, validator } from 'app';

const form = document.getElementById('requestForm');
const email = form.elements.email;
const button = form.querySelector('button[type="submit"]');
const status = formStatus(form);
const validate = validator([emailRule(email)]);

email.addEventListener('input', status.clear);
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  status.clear();
  if (!validate()) return;

  email.readOnly = true;
  busy(button, true, 'جارٍ طلب الرابط…');
  try {
    const data = await api('/unsubscribe-request', { method: 'POST', body: { email: email.value.trim() } });
    status.success(data.message);
  } catch (error) {
    status.error(error.message);
  } finally {
    email.readOnly = false;
    busy(button, false);
  }
});

form.querySelector('[data-init]').hidden = true;
email.disabled = button.disabled = false;
