document.addEventListener('DOMContentLoaded', () => {
  const fab = document.getElementById('buddyFab');
  const panel = document.getElementById('buddyPanel');
  const closeBtn = document.getElementById('buddyClose');
  const form = document.getElementById('buddyForm');
  const input = document.getElementById('buddyInput');
  const messagesBox = document.getElementById('buddyMessages');

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      for (const cookie of document.cookie.split(';')) {
        const c = cookie.trim();
        if (c.startsWith(name + '=')) {
          cookieValue = decodeURIComponent(c.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  function appendBuddyMsg(text, isUser = false, link = null) {
    const wrap = document.createElement('div');
    wrap.className = `d-flex mb-2 ${isUser ? 'justify-content-end' : 'justify-content-start'}`;
    const bubble = document.createElement('div');
    bubble.className = isUser ? 'fb-bubble-me small' : 'fb-bubble-other small';
    bubble.textContent = text;
    if (link && link.url) {
      const a = document.createElement('a');
      a.href = link.url;
      a.className = 'd-block mt-1 fw-bold text-fb-purple';
      a.textContent = link.label + ' →';
      bubble.appendChild(a);
    }
    wrap.appendChild(bubble);
    messagesBox.appendChild(wrap);
    messagesBox.scrollTop = messagesBox.scrollHeight;
  }

  async function sendBuddyQuery(text) {
    if (!text.trim()) return;
    appendBuddyMsg(text, true);
    try {
      const res = await fetch('/api/buddy-assistant/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCookie('csrftoken') || '' },
        body: JSON.stringify({ message: text }),
      });
      const data = await res.json();
      appendBuddyMsg(data.reply || 'How can I help you today?', false, data.link);
    } catch (e) {
      appendBuddyMsg('Sorry, I could not reach Buddy right now.', false);
    }
  }

  if (fab && panel) {
    fab.addEventListener('click', () => panel.classList.toggle('open'));
    if (closeBtn) closeBtn.addEventListener('click', () => panel.classList.remove('open'));
    document.querySelectorAll('.buddy-chip').forEach(chip => {
      chip.addEventListener('click', () => sendBuddyQuery(chip.dataset.query));
    });
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        const val = input.value;
        input.value = '';
        sendBuddyQuery(val);
      });
    }
  }

  const reqRadios = document.querySelectorAll('input[name="request_type"]');
  const roomOfferFields = document.getElementById('roomOfferFields');
  function toggleReqFields() {
    if (!roomOfferFields) return;
    const checked = document.querySelector('input[name="request_type"]:checked');
    roomOfferFields.style.display = (checked && checked.value === 'NEED_ROOM') ? 'none' : 'block';
  }
  if (reqRadios.length) {
    reqRadios.forEach(r => r.addEventListener('change', toggleReqFields));
    toggleReqFields();
  }
});
