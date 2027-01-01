// Browser speech primitives for the OFBiz assistant UI.
// Every function is a no-op when the browser does not expose Web Speech APIs
// (for example in jsdom), so tests and unsupported browsers stay functional.

export function getSpeechRecognitionCtor() {
  if (typeof window === 'undefined') return null;
  return window.SpeechRecognition || window.webkitSpeechRecognition || null;
}

export function canListen() {
  return Boolean(getSpeechRecognitionCtor());
}

export function canSpeak() {
  if (typeof window === 'undefined') return false;
  return (
    typeof window.speechSynthesis?.speak === 'function' &&
    typeof window.SpeechSynthesisUtterance === 'function'
  );
}

export function speechText(text) {
  return String(text || '')
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/[*_`#>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export function speak(text, { rate = 1 } = {}) {
  if (!canSpeak()) return false;
  const clean = speechText(text);
  if (!clean) return false;
  try {
    window.speechSynthesis.cancel();
    const utterance = new window.SpeechSynthesisUtterance(clean);
    utterance.lang = 'en-US';
    utterance.rate = rate;
    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    return false;
  }
}

export function stopSpeaking() {
  if (typeof window === 'undefined' || typeof window.speechSynthesis?.cancel !== 'function') return;
  try {
    window.speechSynthesis.cancel();
  } catch {
    // Ignore synthesis cancellation errors.
  }
}

export function startRecognition({ onTranscript, onError, onEnd, lang = 'en-US' } = {}) {
  const Ctor = getSpeechRecognitionCtor();
  if (!Ctor) {
    onError?.('Speech recognition is not supported in this browser.');
    return null;
  }
  try {
    const recognizer = new Ctor();
    recognizer.lang = lang;
    recognizer.continuous = false;
    recognizer.interimResults = true;
    recognizer.onresult = (event) => {
      let transcript = '';
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        transcript += event.results[i][0]?.transcript || '';
      }
      const last = event.results[event.results.length - 1];
      onTranscript?.(transcript, Boolean(last?.isFinal));
    };
    recognizer.onerror = (event) => onError?.(event?.error || 'Speech recognition failed.');
    recognizer.onend = () => onEnd?.();
    recognizer.start();
    return recognizer;
  } catch (err) {
    onError?.(err?.message || 'Could not start speech recognition.');
    return null;
  }
}
