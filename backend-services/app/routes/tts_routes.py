from starlette.routing import Route
from starlette.responses import StreamingResponse, Response
from app.services.tts_service import TTSService 


tts_service = TTSService()

async def tts_endpoint(request):
    """
    STREAMING TTS - Phát audio ngay khi generate (nhanh hơn 1-2s)
    Chỉnh USE_STREAMING = False ở dưới để dùng complete buffering
    """
    USE_STREAMING = True  # ← Toggle này để chọn streaming hay buffering
    
    text = request.query_params.get("text")
    if not text:
        return Response(b"", status_code=400)
    
    try:
        if USE_STREAMING:
            # ===== STREAMING MODE (nhanh) =====
            async def audio_generator():
                async for chunk in tts_service.stream_speech_async(text):
                    yield chunk
            
            return StreamingResponse(
                audio_generator(),
                status_code=200,
                media_type="audio/mpeg",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Transfer-Encoding": "chunked",
                    "Cache-Control": "no-cache"
                }
            )
        else:
            # ===== BUFFERING MODE (safe fallback) =====
            import io
            audio_buffer = io.BytesIO()
            
            async for chunk in tts_service.stream_speech_async(text):
                audio_buffer.write(chunk)
            
            audio_data = audio_buffer.getvalue()
            
            if not audio_data:
                return Response(b"", status_code=500)
            
            return Response(
                audio_data,
                status_code=200,
                media_type="audio/mpeg",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Content-Length": str(len(audio_data)),
                    "Cache-Control": "no-cache"
                }
            )
    
    except Exception as e:
        print(f"[TTS ERROR] {e}")
        import traceback
        traceback.print_exc()
        return Response(b"", status_code=500)

async def tts_options(request):
    return Response(
        b"",
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
        }
    )

asgi_routes = [
    Route("/tts", endpoint=tts_endpoint, methods=["GET"]),
    Route("/tts", endpoint=tts_options, methods=["OPTIONS"]),
]