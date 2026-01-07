const chatEl = document.getElementById('chat');
const formEl = document.getElementById('composer');
const inputEl = document.getElementById('messageInput');
const resetBtn = document.getElementById('resetBtn');
const suggEl = document.getElementById('suggestions');

function renderMessage({ sender, text, html }) {
  const wrap = document.createElement('div');
  wrap.className = `msg msg--${sender}`;
  const bubble = document.createElement('div');
  bubble.className = 'msg__bubble';
  if (html) {
    bubble.innerHTML = text; // trusted server-generated HTML
  } else {
    bubble.innerHTML = `${escapeHtml(text)}`;
  }
  const role = document.createElement('div');
  role.className = 'msg__role';
  role.textContent = sender === 'bot' ? 'Bot' : 'You';
  wrap.appendChild(bubble);
  wrap.appendChild(role);
  chatEl.appendChild(wrap);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function escapeHtml(str) {
  return String(str)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

async function loadInitial() {
  const res = await fetch('/messages');
  const msgs = await res.json();
  chatEl.innerHTML = '';
  msgs.forEach(m => renderMessage(m));
}

formEl.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;

  // Show user immediately
  renderMessage({ sender: 'user', text });
  inputEl.value = '';

  // Typing indicator
  const typing = document.createElement('div');
  typing.className = 'typing';
  typing.textContent = 'Bot is typing…';
  chatEl.appendChild(typing);
  chatEl.scrollTop = chatEl.scrollHeight;

  try {
    const res = await fetch('/message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });
    typing.remove();
    const data = await res.json();
    if (data.error) {
      renderMessage({ sender: 'bot', text: data.error });
      return;
    }
    if (data.reply_html) {
      renderMessage({ sender: 'bot', text: data.reply_html, html: true });
    } else if (data.reply) {
      renderMessage({ sender: 'bot', text: data.reply });
    }
  } catch (err) {
    typing.remove();
    renderMessage({ sender: 'bot', text: 'Sorry, something went wrong. Please try again.' });
  }
});

resetBtn.addEventListener('click', async () => {
  await fetch('/reset', { method: 'POST' });
  await loadInitial();
});

// Load on startup
loadInitial();

// ---------- Place suggestions ----------
let lastSuggestQuery = '';
let stageCache = 'dob';

async function getStage() {
  try {
    const res = await fetch('/stage');
    const data = await res.json();
    stageCache = data.stage || 'dob';
  } catch {}
  return stageCache;
}

function hideSuggestions() {
  suggEl.hidden = true;
  suggEl.innerHTML = '';
}

function showSuggestions(items) {
  if (!items || items.length === 0) {
    hideSuggestions();
    return;
  }
  suggEl.innerHTML = items
    .map((t) => `<div class="suggestions__item" data-val="${escapeHtml(t)}">${escapeHtml(t)}</div>`) 
    .join('');
  suggEl.hidden = false;
}

// Click selection
suggEl.addEventListener('click', async (e) => {
  const item = e.target.closest('.suggestions__item');
  if (!item) return;
  const val = item.getAttribute('data-val');
  hideSuggestions();
  // Auto-submit selected suggestion
  inputEl.value = val;
  formEl.dispatchEvent(new Event('submit'));
});

// Hide on outside click
document.addEventListener('click', (e) => {
  if (!suggEl.hidden && !suggEl.contains(e.target) && e.target !== inputEl) {
    hideSuggestions();
  }
});

// Key events for suggestions
inputEl.addEventListener('input', async () => {
  const text = inputEl.value.trim();
  const st = await getStage();
  if (st !== 'place' || text.length < 2) {
    hideSuggestions();
    return;
  }
  if (text === lastSuggestQuery) return;
  lastSuggestQuery = text;
  try {
    const res = await fetch(`/suggest_places?q=${encodeURIComponent(text)}`);
    const items = await res.json();
    showSuggestions(items);
  } catch {
    hideSuggestions();
  }
});
