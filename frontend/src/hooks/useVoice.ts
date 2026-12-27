/* Listening and speaking through the browser. Nothing is recorded or sent by us; the browser's own service turns speech into text. */
import { useCallback, useEffect, useRef, useState } from 'react';
import { speechRecognitionCtor, type SpeechRec } from '../types/speech';
import { bestVoice, listeningLanguage, speakable } from '../utils/voice';

export type VoiceState = 'idle' | 'listening' | 'speaking';
const QUIET_ROUNDS = 8;                    // the browser stops listening after some seconds of silence; so often it starts again

const synth = () => (typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null);

export function useVoice(onHeard: (text: string) => void) {
  const [state, setState] = useState<VoiceState>('idle');
  const [heard, setHeard] = useState('');
  const [problem, setProblem] = useState<string | null>(null);
  const [handsFree, setHandsFree] = useState(false);
  const hands = useRef(false);
  const rec = useRef<SpeechRec | null>(null);
  const quiet = useRef(0);
  const waiting = useRef(0);               // sentences given to the browser and not yet spoken
  const more = useRef(false);              // the answer is still being written
  const report = useRef(onHeard);
  useEffect(() => { report.current = onHeard; }, [onHeard]);

  const hush = useCallback(() => {
    waiting.current = 0;
    more.current = false;
    synth()?.cancel();
  }, []);

  const stopListening = useCallback(() => {
    const r = rec.current;
    rec.current = null;
    r?.abort();
    setHeard('');
  }, []);

  const listen = useCallback(() => {
    const Ctor = speechRecognitionCtor();
    if (!Ctor) return;
    hush();
    stopListening();
    const r = new Ctor();
    let text = '';
    r.lang = listeningLanguage(navigator.languages);
    r.interimResults = true;
    r.continuous = false;
    r.onstart = () => { setState('listening'); setProblem(null); };
    r.onresult = (e) => {
      text = Array.from(e.results, (x) => x[0].transcript).join('').trim();
      setHeard(text);
    };
    r.onerror = (e) => {
      if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
        hands.current = false;
        setHandsFree(false);
        setProblem('The microphone is blocked. Allow it in the address bar of your browser, then try again.');
      } else if (e.error === 'network') {
        setProblem('Your browser could not reach its speech service. You can type instead.');
      }
    };
    r.onend = () => {
      if (rec.current !== r) return;                     // stopped by us, or a newer one is listening
      rec.current = null;
      setHeard('');
      setState('idle');
      if (text) {
        quiet.current = 0;
        report.current(text);
      } else if (hands.current && ++quiet.current < QUIET_ROUNDS) {
        window.setTimeout(() => { if (hands.current && !rec.current) again.current(); }, 250);
      } else {
        hands.current = false;
        setHandsFree(false);
      }
    };
    rec.current = r;
    try { r.start(); } catch { rec.current = null; setState('idle'); }
  }, [hush, stopListening]);
  const again = useRef(listen);
  useEffect(() => { again.current = listen; }, [listen]);

  /** Everything is said and nothing more is coming: listen again in a hands-free conversation. */
  const settle = useCallback(() => {
    if (waiting.current > 0 || more.current) return;
    setState('idle');
    if (hands.current) again.current();
  }, []);

  /** Speaks a piece of the answer after the ones before it. */
  const say = useCallback((piece: string) => {
    const s = synth();
    const words = speakable(piece);
    if (!s || !words) return;
    const u = new SpeechSynthesisUtterance(words);
    const voice = bestVoice(s.getVoices());
    if (voice) { u.voice = voice; u.lang = voice.lang; }
    u.onend = u.onerror = () => {
      if (waiting.current === 0) return;                 // hushed in the meantime
      waiting.current -= 1;
      settle();
    };
    waiting.current += 1;
    setState('speaking');
    s.speak(u);
  }, [settle]);

  const begin = useCallback(() => { hush(); stopListening(); more.current = true; }, [hush, stopListening]);
  const end = useCallback(() => { more.current = false; settle(); }, [settle]);

  const interrupt = useCallback(() => {
    hush();
    setState('idle');
    if (hands.current) again.current();
  }, [hush]);

  const setConversation = useCallback((on: boolean) => {
    hands.current = on;
    quiet.current = 0;
    setHandsFree(on);
    if (on) listen();
    else { hush(); stopListening(); setState('idle'); }
  }, [listen, hush, stopListening]);

  useEffect(() => () => { hands.current = false; rec.current?.abort(); rec.current = null; synth()?.cancel(); }, []);

  return { state, heard, problem, handsFree, canListen: speechRecognitionCtor() !== undefined, canSpeak: synth() !== null,
    listen, finishListening: () => rec.current?.stop(), begin, say, end, interrupt, setConversation };
}
