const chatBox = document.getElementById('chatBox');
const historyList = document.getElementById('historyList');
const commandInput = document.getElementById('commandInput');
const statusText = document.getElementById('statusText');
const statusPill = document.getElementById('statusPill');
const voiceBtn = document.getElementById('voiceBtn');
const sendBtn = document.getElementById('sendBtn');
const themeToggle = document.getElementById('themeToggle');
const photoForm = document.getElementById('photoForm');
const voiceOutputToggle = document.getElementById('voiceOutputToggle');
const voiceName = document.getElementById('voiceName');

let voiceOutputEnabled = true;
let preferredVoice = null;
let speechToken = 0;

function setStatus(text, tone = 'ready') {
  statusText.textContent = text;
  statusPill.textContent = text;
  statusPill.style.background = tone === 'error' ? 'rgba(248, 113, 113, 0.16)' : 'rgba(56, 189, 248, 0.16)';
}

function appendBubble(text, who = 'assistant') {
  const bubble = document.createElement('div');
  bubble.className = `bubble ${who}`;
  bubble.textContent = text;
  chatBox.appendChild(bubble);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function findMaleVoice() {
  if (!('speechSynthesis' in window)) {
    voiceName.textContent = 'Browser voice unavailable';
    return null;
  }

  const voices = window.speechSynthesis.getVoices();
  const maleVoiceNames = ['david', 'mark', 'george', 'daniel', 'alex', 'ravi', 'google uk english male'];
  const englishVoices = voices.filter(voice => voice.lang && voice.lang.toLowerCase().startsWith('en'));
  const maleVoice = englishVoices.find(voice => {
    const name = voice.name.toLowerCase();
    return maleVoiceNames.some(keyword => name.includes(keyword));
  });

  preferredVoice = maleVoice || englishVoices[0] || voices[0] || null;
  voiceName.textContent = preferredVoice ? `Voice: ${preferredVoice.name}` : 'No system voice found';
  return preferredVoice;
}

async function speakWithServerFallback(text) {
  if (!voiceOutputEnabled) return;
  try {
    await fetch('/api/speak', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
  } catch (error) {
    console.error('Server speech fallback failed:', error);
  }
}

function speakResponse(text) {
  if (!voiceOutputEnabled || !text) return;

  if (!('speechSynthesis' in window)) {
    speakWithServerFallback(text);
    return;
  }

  const currentToken = Date.now();
  speechToken = currentToken;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text.replace(/[•→]/g, ' '));
  utterance.voice = preferredVoice || findMaleVoice();
  utterance.rate = 0.78;
  utterance.pitch = 0.82;
  utterance.volume = 1;

  utterance.onstart = () => {
    if (!voiceOutputEnabled || speechToken !== currentToken) {
      window.speechSynthesis.cancel();
      return;
    }
    setStatus('Speaking...', 'ready');
    voiceBtn.classList.add('speaking');
  };
  utterance.onend = () => {
    if (speechToken !== currentToken) return;
    setStatus('Ready', 'ready');
    voiceBtn.classList.remove('speaking');
  };
  utterance.onerror = () => {
    voiceBtn.classList.remove('speaking');
    if (voiceOutputEnabled && speechToken === currentToken) {
      speakWithServerFallback(text);
    }
  };

  if (voiceOutputEnabled) {
    window.speechSynthesis.speak(utterance);
  }
}

async function loadHistory() {
  try {
    const res = await fetch('/api/history');
    const data = await res.json();
    historyList.innerHTML = '';
    (data.history || []).slice().reverse().slice(0, 8).forEach(item => {
      const li = document.createElement('li');
      li.textContent = `${item.command} → ${item.response}`;
      historyList.appendChild(li);
    });
  } catch (error) {
    console.error(error);
  }
}

async function sendCommand(command) {
  if (!command.trim()) {
    setStatus('Empty command. Please type something.', 'error');
    return;
  }

  appendBubble(command, 'user');
  setStatus('Processing...', 'ready');

  try {
    const res = await fetch('/api/command', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ command })
    });
    const result = await res.json();

    if (result && result.response) {
      appendBubble(result.response, 'assistant');
      speakResponse(result.response);
      setStatus('Ready', 'ready');
      await loadHistory();
    } else {
      setStatus('Unknown response from assistant.', 'error');
    }
  } catch (error) {
    setStatus('Something went wrong while contacting the server.', 'error');
  }
}

voiceBtn.addEventListener('click', async () => {
  setStatus('Listening...', 'ready');
  voiceBtn.classList.add('listening');

  try {
    const res = await fetch('/api/listen', { method: 'POST' });
    const result = await res.json();
    voiceBtn.classList.remove('listening');

    if (result.status === 'success' && result.text) {
      commandInput.value = result.text;
      setStatus('Speech recognized. Sending command...', 'ready');
      await sendCommand(result.text);
    } else {
      setStatus(result.message || 'Voice command failed.', 'error');
    }
  } catch (error) {
    voiceBtn.classList.remove('listening');
    setStatus('Microphone or voice service is unavailable.', 'error');
  }
});

sendBtn.addEventListener('click', () => sendCommand(commandInput.value));
commandInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') sendCommand(commandInput.value);
});

voiceOutputToggle.addEventListener('click', () => {
  voiceOutputEnabled = !voiceOutputEnabled;
  speechToken = Date.now();
  voiceOutputToggle.classList.toggle('active', voiceOutputEnabled);
  voiceOutputToggle.textContent = voiceOutputEnabled ? 'Voice Output On' : 'Voice Output Off';
  localStorage.setItem('voiceOutputEnabled', String(voiceOutputEnabled));
  if (!voiceOutputEnabled) {
    voiceBtn.classList.remove('speaking');
    setStatus('Voice output off', 'ready');
  }
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
});

document.querySelectorAll('.chip').forEach(button => {
  button.addEventListener('click', () => sendCommand(button.dataset.command));
});

photoForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById('photoInput');
  if (!fileInput.files.length) {
    setStatus('Choose an image before uploading.', 'error');
    return;
  }

  const formData = new FormData();
  formData.append('photo', fileInput.files[0]);

  try {
    const res = await fetch('/api/upload-photo', { method: 'POST', body: formData });
    const result = await res.json();
    setStatus(result.message || 'Photo uploaded.', result.status === 'success' ? 'ready' : 'error');
  } catch (error) {
    setStatus('File upload failed.', 'error');
  }
});

themeToggle.addEventListener('click', () => {
  document.documentElement.classList.toggle('light');
  themeToggle.textContent = document.documentElement.classList.contains('light') ? '☀️ Light Mode' : '🌙 Dark Mode';
});

const savedVoicePreference = localStorage.getItem('voiceOutputEnabled');
if (savedVoicePreference === 'false') {
  voiceOutputEnabled = false;
  voiceOutputToggle.classList.remove('active');
  voiceOutputToggle.textContent = 'Voice Output Off';
}

appendBubble('Hello! I am Aarav, your bilingual AI Voice Assistant. Ask me to open websites, play music, take notes, remember your name, or answer in simple Hindi and English.', 'assistant');
setStatus('Ready', 'ready');
loadHistory();
findMaleVoice();

if ('speechSynthesis' in window) {
  window.speechSynthesis.onvoiceschanged = findMaleVoice;
}
