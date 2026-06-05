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
const continuousToggle = document.getElementById('continuousToggle');
const stopListeningBtn = document.getElementById('stopListeningBtn');
const typingIndicator = document.getElementById('typingIndicator');

const introMessage = 'Hello Kalpana, I am VoxiAI, your personal AI voice assistant. How can I help you today?';

let voiceOutputEnabled = true;
let continuousListening = false;
let listenInProgress = false;
let preferredVoice = null;
let speechToken = 0;
let unclearSpeechCount = 0;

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

function appendSuggestions(suggestions = []) {
  if (!suggestions.length) return;

  const row = document.createElement('div');
  row.className = 'suggestion-row';
  suggestions.forEach(label => {
    const button = document.createElement('button');
    button.className = 'chip';
    button.type = 'button';
    button.textContent = label;
    button.addEventListener('click', () => sendCommand(label));
    row.appendChild(button);
  });
  chatBox.appendChild(row);
  chatBox.scrollTop = chatBox.scrollHeight;
}

function setProcessing(isProcessing) {
  typingIndicator.hidden = !isProcessing;
}

function findNaturalVoice() {
  if (!('speechSynthesis' in window)) {
    voiceName.textContent = 'Browser voice unavailable';
    return null;
  }

  const voices = window.speechSynthesis.getVoices();
  const preferredNames = ['david', 'mark', 'george', 'daniel', 'alex', 'ravi', 'google uk english male', 'zira'];
  const englishVoices = voices.filter(voice => voice.lang && voice.lang.toLowerCase().startsWith('en'));
  const matchedVoice = englishVoices.find(voice => {
    const name = voice.name.toLowerCase();
    return preferredNames.some(keyword => name.includes(keyword));
  });

  preferredVoice = matchedVoice || englishVoices[0] || voices[0] || null;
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
  return new Promise(resolve => {
    if (!voiceOutputEnabled || !text) {
      resolve();
      return;
    }

    if (!('speechSynthesis' in window)) {
      speakWithServerFallback(text).finally(resolve);
      return;
    }

    const currentToken = Date.now();
    speechToken = currentToken;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text.replace(/[-]/g, ' '));
    utterance.voice = preferredVoice || findNaturalVoice();
    utterance.rate = 0.86;
    utterance.pitch = 0.92;
    utterance.volume = 1;

    utterance.onstart = () => {
      if (!voiceOutputEnabled || speechToken !== currentToken) {
        window.speechSynthesis.cancel();
        resolve();
        return;
      }
      setStatus('Speaking...', 'ready');
      voiceBtn.classList.add('speaking');
    };

    utterance.onend = () => {
      if (speechToken !== currentToken) return;
      setStatus(continuousListening ? 'Listening...' : 'Ready', 'ready');
      voiceBtn.classList.remove('speaking');
      resolve();
    };

    utterance.onerror = () => {
      voiceBtn.classList.remove('speaking');
      if (voiceOutputEnabled && speechToken === currentToken) {
        speakWithServerFallback(text).finally(resolve);
      } else {
        resolve();
      }
    };

    window.speechSynthesis.speak(utterance);
  });
}

async function loadHistory() {
  try {
    const res = await fetch('/api/history');
    const data = await res.json();
    historyList.innerHTML = '';
    (data.history || []).slice().reverse().slice(0, 8).forEach(item => {
      const li = document.createElement('li');
      li.textContent = `${item.command} -> ${item.response}`;
      historyList.appendChild(li);
    });
  } catch (error) {
    console.error(error);
  }
}

async function sendCommand(command) {
  const cleanCommand = (command || '').trim();
  if (!cleanCommand) {
    setStatus('Empty command. Please type something.', 'error');
    return;
  }

  appendBubble(cleanCommand, 'user');
  commandInput.value = '';
  setStatus('Processing...', 'ready');
  setProcessing(true);

  try {
    const res = await fetch('/api/command', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ command: cleanCommand })
    });
    const result = await res.json();

    if (result && result.response) {
      appendBubble(result.response, 'assistant');
      appendSuggestions(result.suggestions || []);

      if (result.action === 'clear') {
        chatBox.innerHTML = '';
        appendBubble('Chat history cleared.', 'assistant');
      }

      await speakResponse(result.voice_response || result.response);
      setStatus(continuousListening ? 'Listening...' : 'Ready', 'ready');
      await loadHistory();

      if (continuousListening) {
        window.setTimeout(() => listenOnce(true), 700);
      }
    } else {
      setStatus('Unknown response from VoxiAI.', 'error');
    }
  } catch (error) {
    setStatus('Something went wrong while contacting the server.', 'error');
  } finally {
    setProcessing(false);
  }
}

async function listenOnce(fromContinuous = false) {
  if (listenInProgress) return;
  if (fromContinuous && !continuousListening) return;

  listenInProgress = true;
  setStatus('Listening...', 'ready');
  voiceBtn.classList.add('listening');

  try {
    const res = await fetch('/api/listen', { method: 'POST' });
    const result = await res.json();
    voiceBtn.classList.remove('listening');
    listenInProgress = false;

    if (fromContinuous && !continuousListening) return;

    if (result.status === 'success' && result.text) {
      unclearSpeechCount = 0;
      commandInput.value = result.text;
      setStatus('Speech recognized. Sending command...', 'ready');
      await sendCommand(result.text);
    } else {
      unclearSpeechCount += 1;
      if (continuousListening && unclearSpeechCount >= 3) {
        appendBubble('I could not hear clearly. Please try again.', 'assistant');
        stopContinuousListening('I could not hear clearly. Please try again.');
        unclearSpeechCount = 0;
        return;
      }

      setStatus(result.message || 'I could not hear clearly.', result.status === 'error' ? 'error' : 'ready');
      if (continuousListening) {
        window.setTimeout(() => listenOnce(true), 1000);
      }
    }
  } catch (error) {
    voiceBtn.classList.remove('listening');
    listenInProgress = false;
    setStatus('Microphone or voice service is unavailable.', 'error');
    if (continuousListening) stopContinuousListening('Ready');
  }
}

function updateContinuousToggle() {
  continuousToggle.classList.toggle('active', continuousListening);
  continuousToggle.textContent = continuousListening ? 'Continuous Listening: ON' : 'Continuous Listening: OFF';
  voiceBtn.textContent = continuousListening ? 'Listening' : 'Mic';
}

function stopContinuousListening(status = 'Ready') {
  continuousListening = false;
  unclearSpeechCount = 0;
  voiceBtn.classList.remove('listening');
  updateContinuousToggle();
  setStatus(status, status === 'Ready' ? 'ready' : 'error');
}

voiceBtn.addEventListener('click', () => listenOnce(false));

continuousToggle.addEventListener('click', () => {
  continuousListening = !continuousListening;
  updateContinuousToggle();
  if (continuousListening) {
    unclearSpeechCount = 0;
    listenOnce(true);
  } else {
    stopContinuousListening();
  }
});

stopListeningBtn.addEventListener('click', () => stopContinuousListening());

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

document.querySelectorAll('[data-command]').forEach(button => {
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
  themeToggle.textContent = document.documentElement.classList.contains('light') ? 'Light Mode' : 'Dark Mode';
});

const savedVoicePreference = localStorage.getItem('voiceOutputEnabled');
if (savedVoicePreference === 'false') {
  voiceOutputEnabled = false;
  voiceOutputToggle.classList.remove('active');
  voiceOutputToggle.textContent = 'Voice Output Off';
}

appendBubble(introMessage, 'assistant');
setStatus('Ready', 'ready');
updateContinuousToggle();
loadHistory();
findNaturalVoice();

if ('speechSynthesis' in window) {
  window.speechSynthesis.onvoiceschanged = findNaturalVoice;
}
