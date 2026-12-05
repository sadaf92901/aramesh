from .base import SpeechProvider
from .avalai import AvalAISpeechProvider
from .gemini import GeminiSpeechProvider
try:
    from .vosk import VoskProvider
except ImportError:
    VoskProvider = None
__all__ = ['SpeechProvider', 'AvalAISpeechProvider','VoskProvider','GeminiSpeechProvider']