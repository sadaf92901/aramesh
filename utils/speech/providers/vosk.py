import os
import json
import wave
import subprocess
import imageio_ffmpeg
from .base import SpeechProvider
from utils.logger import logger


class VoskProvider(SpeechProvider):
    """Provider محلی برای تبدیل صوت به متن (آفلاین)"""

    def __init__(self):
        try:
            from vosk import Model
            self.model_path = os.path.join(os.getcwd(), "models", "vosk-fa")

            if not os.path.exists(self.model_path):
                logger.error(f"❌ مدل Vosk در مسیر {self.model_path} پیدا نشد.")
                self.model = None
                return

            logger.info("🔄 در حال لود مدل Vosk...")
            self.model = Model(self.model_path)
            logger.info("✅ مدل Vosk لود شد.")
        except ImportError:
            logger.error("❌ پکیج vosk نصب نیست. (pip install vosk)")
            self.model = None

    def is_available(self):
        return self.model is not None

    def transcribe(self, audio_path):
        if not self.is_available():
            return None

        try:
            # 🆕 گرفتن مسیر ffmpeg از imageio
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

            # ساخت مسیر فایل wav موقت
            temp_wav = audio_path.rsplit('.', 1)[0] + "_vosk.wav"

            # 🆕 استفاده مستقیم از ffmpeg برای تبدیل به wav mono 16k
            # این کار pydub و ffprobe رو کاملاً دور می‌زنه
            cmd = [
                ffmpeg_exe,
                "-y",  # بازنویسی فایل قبلی
                "-i", audio_path,  # فایل ورودی
                "-ar", "16000",  # نرخ نمونه‌برداری ۱۶۰۰۰ (نیاز Vosk)
                "-ac", "1",  # تک کانال (mono)
                "-f", "wav",  # فرمت خروجی
                temp_wav  # فایل خروجی
            ]

            # اجرای ffmpeg بدون نمایش خروجی در کنسول
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # حالا فایل wav رو به Vosk می‌دیم
            wf = wave.open(temp_wav, "rb")
            from vosk import KaldiRecognizer
            rec = KaldiRecognizer(self.model, wf.getframerate())

            result_text = ""
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    result_text += result.get("text", "") + " "

            final_result = json.loads(rec.FinalResult())
            result_text += final_result.get("text", "")
            wf.close()

            # پاک کردن فایل موقت
            if os.path.exists(temp_wav):
                os.remove(temp_wav)

            return result_text.strip() or None

        except Exception as e:
            logger.error(f"❌ خطا در Vosk transcribe: {e}")
            return None