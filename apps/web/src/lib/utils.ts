import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * Shuffle an array of quiz options (Fisher-Yates) without mutating the source,
 * while preserving canonical fixed-scale orders (TRUE/FALSE/NOT GIVEN, 对/错).
 */
export function shuffleQuizOptions(options: string[]): string[] {
  const items = [...options];
  if (items.length <= 1) return items;

  const upperMap = new Map(items.map((opt) => [opt.trim().toUpperCase(), opt]));
  if (
    upperMap.size === 3 &&
    upperMap.has("TRUE") &&
    upperMap.has("FALSE") &&
    upperMap.has("NOT GIVEN")
  ) {
    return [
      upperMap.get("TRUE")!,
      upperMap.get("FALSE")!,
      upperMap.get("NOT GIVEN")!,
    ];
  }
  if (
    upperMap.size === 3 &&
    upperMap.has("YES") &&
    upperMap.has("NO") &&
    upperMap.has("NOT GIVEN")
  ) {
    return [
      upperMap.get("YES")!,
      upperMap.get("NO")!,
      upperMap.get("NOT GIVEN")!,
    ];
  }
  if (items.length === 2) {
    const first = items[0].trim();
    const second = items[1].trim();
    if (first.startsWith("错") && second.startsWith("对")) {
      return [items[1], items[0]];
    }
    if (first.startsWith("对") && second.startsWith("错")) {
      return items;
    }
  }

  for (let i = items.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [items[i], items[j]] = [items[j], items[i]];
  }
  return items;
}

// =============================================================================
// SINGLE-ENGINE ZERO-OVERLAP NATIVE AUDIO PLAYER
// Eliminates the dual-engine race condition where Web Speech API and /api/tts
// played the same sentence twice (~300ms apart).
// =============================================================================
let playbackToken = 0;
let activeAudioElement: HTMLAudioElement | null = null;
const activeUtterances = new Set<SpeechSynthesisUtterance>();
const activeTimers = new Set<ReturnType<typeof setTimeout>>();
let lastTriggerKey = "";
let lastTriggerTime = 0;

export interface SpeakAudioOptions {
  rate?: number;
  onStart?: () => void;
  onEnd?: () => void;
  onError?: () => void;
}

function clearTrackedTimers(): void {
  activeTimers.forEach((timerId) => clearTimeout(timerId));
  activeTimers.clear();
}

function detachAudioElement(audio: HTMLAudioElement | null): void {
  if (!audio) return;
  try {
    audio.onplay = null;
    audio.onended = null;
    audio.onerror = null;
    audio.onpause = null;
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
  } catch {
    // ignore browser media cleanup edge cases
  }
}

/**
 * Clean explanatory notes, speaker labels, and slashes from text before TTS
 * so Chinese/English pronunciation sounds natural and never reads metadata.
 */
function sanitizeTextForTTS(rawText: string, lang: "en" | "zh"): string {
  let text = rawText.replace(/\r\n/g, "\n").trim();
  if (!text) return "";

  if (lang === "zh") {
    // Strip parenthetical Vietnamese / Pinyin notes inside Chinese examples, e.g. "(Bỏ 以上!)"
    text = text.replace(/\s*\([^)]*[a-zA-ZàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđĐāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ][^)]*\)/g, "");
    // Strip leading speaker tags per line (e.g. "女：", "男：", "A:", "B:")
    text = text.replace(/^(?:[A-Za-z]\s*\([^)]*\)|[A-Za-z]|女|男|店员|顾客|老师|学生)\s*[:：]\s*/gm, "");
    // Turn slash separators between two sample clauses into a natural Chinese pause
    text = text.replace(/\s*\/\s*/g, "，");
  } else {
    // Strip dialogue speaker tags at line starts in English transcripts
    text = text.replace(
      /^(?:Woman|Man|Agent|Passenger|Manager|Coordinator|Receptionist|Lecturer|Announcement|Maya|Speaker\s*[A-Z0-9]?)\s*:\s*/gim,
      ""
    );
    text = text.replace(/\s*\/\s*/g, ", ");
  }

  return text.replace(/\s+/g, " ").trim();
}

/**
 * Split long passages into clean <= 155-char chunks at natural punctuation
 * boundaries so Google Translate TTS never hits its 200-char limit or truncates.
 */
function splitTextIntoTtsChunks(text: string, maxLen = 155): string[] {
  if (text.length <= maxLen) return [text];

  const segments = text
    .split(/(?<=[。！？.!?;；\n])\s*/)
    .map((s) => s.trim())
    .filter(Boolean);

  const chunks: string[] = [];
  let current = "";

  for (const seg of segments) {
    if (seg.length > maxLen) {
      if (current) {
        chunks.push(current);
        current = "";
      }
      const subParts = seg
        .split(/(?<=[，,、：:])\s*/)
        .map((s) => s.trim())
        .filter(Boolean);
      let subBuf = "";
      for (const part of subParts) {
        if ((subBuf + " " + part).trim().length <= maxLen) {
          subBuf = subBuf ? `${subBuf} ${part}` : part;
        } else {
          if (subBuf) chunks.push(subBuf);
          subBuf = part.slice(0, maxLen);
        }
      }
      if (subBuf) chunks.push(subBuf);
      continue;
    }

    const candidate = current ? `${current} ${seg}` : seg;
    if (candidate.length <= maxLen) {
      current = candidate;
    } else {
      if (current) chunks.push(current);
      current = seg;
    }
  }

  if (current) chunks.push(current);
  return chunks.length > 0 ? chunks : [text.slice(0, maxLen)];
}

/**
 * Stop any active audio stream or Web Speech synthesis immediately.
 */
export function stopNativeAudio(): void {
  playbackToken += 1;
  clearTrackedTimers();

  if (activeAudioElement) {
    detachAudioElement(activeAudioElement);
    activeAudioElement = null;
  }

  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    try {
      activeUtterances.forEach((utt) => {
        utt.onstart = null;
        utt.onend = null;
        utt.onerror = null;
      });
      activeUtterances.clear();
      window.speechSynthesis.cancel();
    } catch {
      // ignore
    }
  }
}

function speakChunkViaWebSpeech(
  chunk: string,
  lang: "en" | "zh",
  rate: number,
  token: number,
  onStarted: () => void,
  onDone: () => void,
  onFail: () => void
): void {
  if (
    token !== playbackToken ||
    typeof window === "undefined" ||
    !("speechSynthesis" in window)
  ) {
    onFail();
    return;
  }

  try {
    if (window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
    }

    const voices = window.speechSynthesis.getVoices() || [];
    const targetPrefix = lang === "zh" ? "zh" : "en";
    const matchingVoices = voices.filter((v) =>
      v.lang.toLowerCase().replace("_", "-").startsWith(targetPrefix)
    );
    // Prefer local native voice when available to avoid remote latency
    const matchedVoice =
      matchingVoices.find((v) => v.localService) || matchingVoices[0];

    if (lang === "zh" && !matchedVoice) {
      onFail();
      return;
    }

    const utterance = new SpeechSynthesisUtterance(chunk);
    utterance.lang = lang === "zh" ? "zh-CN" : "en-US";
    utterance.rate = rate;
    if (matchedVoice) {
      utterance.voice = matchedVoice;
    }

    let finished = false;
    activeUtterances.add(utterance);

    utterance.onstart = () => {
      if (token !== playbackToken) return;
      onStarted();
    };

    utterance.onend = () => {
      activeUtterances.delete(utterance);
      if (token !== playbackToken || finished) return;
      finished = true;
      onDone();
    };

    utterance.onerror = (event: SpeechSynthesisErrorEvent) => {
      activeUtterances.delete(utterance);
      if (token !== playbackToken || finished) return;
      if (event?.error === "canceled" || event?.error === "interrupted") {
        return;
      }
      finished = true;
      onFail();
    };

    window.speechSynthesis.speak(utterance);
  } catch {
    onFail();
  }
}

function speakChunkViaApiTts(
  chunk: string,
  lang: "en" | "zh",
  rate: number,
  token: number,
  onStarted: () => void,
  onDone: () => void,
  onFailBeforeStart: () => void,
  onFailAfterStart: () => void
): void {
  if (token !== playbackToken) return;

  const url = `/api/tts?text=${encodeURIComponent(chunk)}&lang=${lang}`;
  const audio = new Audio();
  try {
    (audio as unknown as { referrerPolicy?: string }).referrerPolicy =
      "no-referrer";
  } catch {
    // ignore
  }
  audio.preload = "auto";
  audio.src = url;
  if (rate > 0) {
    audio.playbackRate = rate;
  }

  activeAudioElement = audio;
  let started = false;
  let settled = false;

  const handleFailure = () => {
    if (token !== playbackToken || settled) return;
    settled = true;
    if (activeAudioElement === audio) {
      activeAudioElement = null;
    }
    detachAudioElement(audio);
    if (started) {
      onFailAfterStart();
    } else {
      onFailBeforeStart();
    }
  };

  audio.onplay = () => {
    if (token !== playbackToken) {
      detachAudioElement(audio);
      return;
    }
    if (rate > 0 && audio.playbackRate !== rate) {
      audio.playbackRate = rate;
    }
    started = true;
    onStarted();
  };

  audio.onended = () => {
    if (token !== playbackToken || settled) return;
    settled = true;
    if (activeAudioElement === audio) {
      activeAudioElement = null;
    }
    detachAudioElement(audio);
    onDone();
  };

  audio.onerror = handleFailure;

  const playPromise = audio.play();
  if (playPromise !== undefined) {
    playPromise.catch(handleFailure);
  }
}

/**
 * Single-Engine Native Audio Speaker with Clean Sequential Fallback.
 * Primary: Same-origin cached /api/tts MP3 stream (natural native Mandarin & English,
 *          exact playbackRate support, zero browser speechSynthesis overlap).
 * Fallback: Web Speech API ONLY if /api/tts fails before audio starts (never concurrent!).
 */
export function speakNativeAudio(
  text: string,
  lang: "en" | "zh" = "zh",
  optionsOrRate: SpeakAudioOptions | number = 0.95
): void {
  if (typeof window === "undefined" || !text) {
    return;
  }

  const options: SpeakAudioOptions =
    typeof optionsOrRate === "number"
      ? { rate: optionsOrRate }
      : optionsOrRate;

  const rate = options.rate ?? 0.95;
  const cleaned = sanitizeTextForTTS(text, lang);
  if (!cleaned) {
    options.onEnd?.();
    return;
  }

  // Deduplicate accidental rapid double-clicks on the same speaker button (<220ms)
  const triggerKey = `${lang}:${rate}:${cleaned}`;
  const now = Date.now();
  if (
    triggerKey === lastTriggerKey &&
    now - lastTriggerTime < 220 &&
    (activeAudioElement !== null || activeUtterances.size > 0)
  ) {
    return;
  }
  lastTriggerKey = triggerKey;
  lastTriggerTime = now;

  // Cancel any prior audio completely before starting this playback session
  stopNativeAudio();
  const myToken = playbackToken;
  const chunks = splitTextIntoTtsChunks(cleaned, 155);
  let hasNotifiedStart = false;

  const notifyStartOnce = () => {
    if (myToken !== playbackToken || hasNotifiedStart) return;
    hasNotifiedStart = true;
    options.onStart?.();
  };

  const playChunkAt = (chunkIdx: number) => {
    if (myToken !== playbackToken) return;
    if (chunkIdx >= chunks.length) {
      options.onEnd?.();
      return;
    }

    const chunk = chunks[chunkIdx];
    const proceedNext = () => {
      if (myToken !== playbackToken) return;
      if (chunkIdx + 1 >= chunks.length) {
        options.onEnd?.();
      } else {
        const t = setTimeout(() => {
          activeTimers.delete(t);
          playChunkAt(chunkIdx + 1);
        }, 120);
        activeTimers.add(t);
      }
    };

    speakChunkViaApiTts(
      chunk,
      lang,
      rate,
      myToken,
      notifyStartOnce,
      proceedNext,
      // Only fall back to Web Speech API if /api/tts failed BEFORE playing anything
      () => {
        if (myToken !== playbackToken) return;
        speakChunkViaWebSpeech(
          chunk,
          lang,
          rate,
          myToken,
          notifyStartOnce,
          proceedNext,
          () => {
            if (myToken === playbackToken) {
              options.onError?.();
            }
          }
        );
      },
      () => {
        if (myToken === playbackToken) {
          options.onError?.();
        }
      }
    );
  };

  playChunkAt(0);
}
