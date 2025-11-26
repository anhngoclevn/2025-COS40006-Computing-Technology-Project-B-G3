import edge_tts
from langdetect import detect
import asyncio

class TTSService:
    def __init__(self):
        # Giọng mặc định
        self.default_voice_vi = "vi-VN-HoaiMyNeural"  # Giọng nữ tiếng Việt
        self.default_voice_en = "en-US-JennyNeural"   # Giọng nữ tiếng Anh

    async def stream_speech_async(self, text: str, preferred_lang: str = None):
        """
        Phát hiện ngôn ngữ và stream audio chunks bằng edge_tts.
        Đây là một async generator (trình tạo bất đồng bộ).
        """
        if not text or not isinstance(text, str) or text.strip() == "":
            print("[TTS] Empty text provided")
            return

        try:
            # 1. Tự động phát hiện ngôn ngữ
            lang = None
            if preferred_lang:
                lang = preferred_lang.lower()
                print(f"[TTS] Preferred language requested: {lang}")
            if not lang:
                try:
                    lang = detect(text).lower()
                    print(f"[TTS] Detected language: {lang}")
                except Exception as e:
                    print(f"[TTS] Language detection failed: {e}, defaulting to Vietnamese")
                    lang = "vi"

            # 2. Chọn giọng theo ngôn ngữ
            voice = self.default_voice_en if lang.startswith("en") else self.default_voice_vi
            print(f"[TTS] Using voice: {voice}")

            # 3. Stream âm thanh
            communicate = edge_tts.Communicate(text, voice)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    yield chunk["data"]
            
            print("[TTS] Streaming completed successfully")
            
        except Exception as e:
            print(f"[TTS] Error in stream_speech_async: {e}")
            import traceback
            traceback.print_exc()
            raise