from .providers import AvalAISpeechProvider,GeminiSpeechProvider
try:
    from .providers.vosk import VoskProvider
except ImportError:
    VoskProvider = None

from config import get_config
from utils.logger import logger


class SpeechService:
    """سرویس Speech با منطق Fallback (Cloud → Local)"""

    def __init__(self):
        self.config = get_config()
        self.enabled = self.config.SPEECH_ENABLED

        self.cloud_provider = self._create_cloud_provider()
        self.local_provider = VoskProvider() if VoskProvider else None

    def _create_cloud_provider(self):
        if not self.enabled:
            logger.warning("⚠️ Speech غیرفعاله")
            return None

        provider_name = self.config.SPEECH_PROVIDER
        if provider_name == 'avalai':
            return AvalAISpeechProvider()
        elif provider_name == 'gemini':
            return GeminiSpeechProvider()
        else:
            logger.error(f"❌ Provider ناشناخته: {provider_name}")
            return None

    def transcribe(self, audio_path):
        """تبدیل صوت به متن: اول ابری، اگر نشد محلی"""

        # ۱. اولویت با ابری (اگر API Key هست)
        if self.cloud_provider and self.cloud_provider.is_available():
            logger.info("☁️ استفاده از سرویس ابری (Whisper)...")
            result = self.cloud_provider.transcribe(audio_path)
            if result:
                return result
            logger.warning("⚠️ سرویس ابری جواب نداد، می‌رویم سراغ Vosk...")

        # ۲. اگر ابری نیست یا خطا داد → Vosk
        if self.local_provider and self.local_provider.is_available():
            logger.info("💻 استفاده از مدل محلی (Vosk)...")
            return self.local_provider.transcribe(audio_path)

        logger.error("❌ هیچ سرویس تبدیلی در دسترس نیست.")
        return None

    def is_available(self):
        cloud_ok = self.cloud_provider and self.cloud_provider.is_available()
        local_ok = self.local_provider and self.local_provider.is_available()
        return cloud_ok or local_ok


_speech_service = None


def get_speech_service():
    global _speech_service
    if _speech_service is None:
        _speech_service = SpeechService()
    return _speech_service