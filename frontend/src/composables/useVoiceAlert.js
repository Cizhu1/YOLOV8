import { computed, ref } from 'vue'

const STORAGE_KEY = 'mask_detection_voice_alert_enabled'

function isSpeechSupported() {
  return typeof window !== 'undefined'
    && 'speechSynthesis' in window
    && 'SpeechSynthesisUtterance' in window
}

function getStoredEnabled() {
  if (typeof window === 'undefined') return true
  const saved = window.localStorage.getItem(STORAGE_KEY)
  return saved === null ? true : saved === 'true'
}

function getPreferredVoice() {
  if (!isSpeechSupported()) return null
  const voices = window.speechSynthesis.getVoices()
  if (!voices.length) return null

  return voices.find((voice) => /zh(-|_)?cn/i.test(voice.lang))
    || voices.find((voice) => /^zh/i.test(voice.lang))
    || voices[0]
}

function buildViolationMessage(stats = {}) {
  const parts = []

  if (Number(stats.no_mask || 0) > 0) {
    parts.push('请佩戴口罩，谢谢')
  }

  if (Number(stats.improper_mask || 0) > 0) {
    parts.push('请规范佩戴口罩，谢谢')
  }

  return parts.join('，')
}

export function useVoiceAlert(options = {}) {
  const cooldownMs = options.cooldownMs ?? 8000
  const changeMinGapMs = options.changeMinGapMs ?? 2500
  const enabled = ref(getStoredEnabled())
  const supported = ref(isSpeechSupported())
  const lastAnnouncement = ref('')
  const lastSpokenAt = ref(0)
  const lastError = ref('')

  const statusText = computed(() => {
    if (!supported.value) return '当前浏览器不支持语音播报'
    if (!enabled.value) return '语音提醒已关闭'
    if (lastError.value) return lastError.value
    return '语音提醒已开启'
  })

  const persistEnabled = () => {
    if (typeof window === 'undefined') return
    window.localStorage.setItem(STORAGE_KEY, String(enabled.value))
  }

  const stop = () => {
    if (!supported.value) return
    window.speechSynthesis.cancel()
  }

  const setEnabled = (value) => {
    enabled.value = Boolean(value)
    persistEnabled()
    if (!enabled.value) stop()
  }

  const toggleEnabled = () => {
    setEnabled(!enabled.value)
  }

  const speak = (message) => {
    if (!supported.value || !enabled.value || !message) return false

    try {
      const utterance = new window.SpeechSynthesisUtterance(message)
      utterance.lang = 'zh-CN'
      utterance.rate = 1
      utterance.pitch = 1
      utterance.volume = 1

      const voice = getPreferredVoice()
      if (voice) utterance.voice = voice

      stop()
      window.speechSynthesis.speak(utterance)

      lastAnnouncement.value = message
      lastSpokenAt.value = Date.now()
      lastError.value = ''
      return true
    } catch (error) {
      lastError.value = error?.message || '语音播报失败'
      return false
    }
  }

  const announceViolation = (stats, override = {}) => {
    const message = buildViolationMessage(stats)
    if (!message || !enabled.value || !supported.value) return false

    const now = Date.now()
    const elapsed = now - lastSpokenAt.value
    const force = override.force === true
    const changed = message !== lastAnnouncement.value

    if (!force) {
      if (!changed && elapsed < cooldownMs) return false
      if (changed && elapsed < changeMinGapMs) return false
    }

    return speak(message)
  }

  return {
    enabled,
    supported,
    statusText,
    lastAnnouncement,
    setEnabled,
    toggleEnabled,
    stop,
    speak,
    announceViolation,
    buildViolationMessage,
  }
}
