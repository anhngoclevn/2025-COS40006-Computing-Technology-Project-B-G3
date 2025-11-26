from sentence_transformers import SentenceTransformer
from pinecone import Pinecone, ServerlessSpec
import google.generativeai as genai
from datetime import datetime, timedelta
from bson import ObjectId
from config import Config
from flask import jsonify
from langdetect import detect
from app.services.notification_service import create_notification_service
from app.extensions import conversations_collection, admission_collection
from app.utils.prompt_utils import build_admission_chat_prompt
import numpy as np
import hashlib
import re
import time

# ================== SIMPLE CACHE (INLINE) ==================
class _SimpleCache:
    """Lightweight in-memory cache"""
    def __init__(self, max_size=300, ttl_seconds=7200):
        self.cache = {}
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
    
    @staticmethod
    def _hash(text: str) -> str:
        return hashlib.md5(text.lower().strip().encode()).hexdigest()
    
    def get(self, key: str):
        if key in self.cache:
            data, ts = self.cache[key]
            if datetime.now() - ts < timedelta(seconds=self.ttl_seconds):
                print(f"[CACHE HIT] {key[:30]}...")
                return data
            del self.cache[key]
        return None
    
    def set(self, key: str, value):
        if len(self.cache) >= self.max_size:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = (value, datetime.now())
        print(f"[CACHE SET] {key[:30]}...")

_response_cache = _SimpleCache()
_embedding_cache = _SimpleCache(max_size=200)

def detect_language(text):
    try:
        lang = detect(text)
        if lang.startswith("vi"):
            return "vi"
        elif lang.startswith("en"):
            return "en"
        else:
            return "en" 
    except Exception:
        return "en"


# ================== Khởi tạo Pinecone + model ==================
PINECONE_API_KEY = Config.PINECONE_API_KEY
INDEX_NAME = "chatbot"

# Khởi tạo Pinecone client
pc = Pinecone(api_key=PINECONE_API_KEY)

existing_indexes = [idx["name"] for idx in pc.list_indexes()]
if INDEX_NAME not in existing_indexes:
    pc.create_index(
        name=INDEX_NAME,
        dimension=1024,  
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

index = pc.Index(INDEX_NAME)
model = SentenceTransformer("intfloat/multilingual-e5-large")

# ================== Gemini ==================
genai.configure(api_key=Config.GEMINI_API_KEY)


# ================== Helper ==================
def is_unknown_answer(answer: str):
    unknown_phrases = [
        "không có đủ dữ liệu", "không có thông tin", "liên hệ bộ phận tuyển sinh",
        "vui lòng liên hệ hotline", "bạn nên liên hệ hotline", "được tư vấn qua hotline",
        "i do not have enough data", "no information", "tôi chưa có câu trả lời",
        "xin lỗi", "sorry", "liên hệ trực tiếp", "contact directly",
        "tư vấn trực tiếp", "tôi chưa có thông tin về vấn đề này"
    ]
    return any(p in answer.lower() for p in unknown_phrases)


def clean_response_formatting(text: str) -> str:
    import re
    text = text.replace("**", "")
    
    text = re.sub(r'^(\s*)\*\s+', r'\1- ', text, flags=re.MULTILINE)
    
    return text


def get_all_categories_service():
    try:
        categories = admission_collection().distinct("category")
        if not categories:
            categories = [
                "Điều kiện tuyển sinh",
                "Các ngành học",
                "Học phí",
                "Học bổng",
                "Tiêu chuẩn học tập",
                "Quy trình nộp hồ sơ",
                "Lịch nhập học",
                "Chính sách hỗ trợ"
            ]

        print(f"[CATEGORY] ✅ {len(categories)} categories found.")
        return jsonify({"categories": categories}), 200

    except Exception as e:
        print(f"[CATEGORY ERROR] {e}")
        return jsonify({"error": str(e)}), 500


def clean_context_text(text: str):
    text = text.replace("]", "").replace("- -", "-")
    text = text.replace("•", "-").replace("–", "-")
    text = "\n".join([line.strip() for line in text.splitlines() if line.strip()])
    return text.strip()


def chat_logic(conversation_id, prompt, filter_keyword: str = None):
    import time
    t_start = time.time()
    
    # ====== CHECK CACHE FIRST ======
    cached_key = _SimpleCache._hash(prompt)
    cached_response = _response_cache.get(cached_key)
    if cached_response:
        return cached_response
    
    t1 = time.time()
    user_lang = detect_language(prompt)
    
    # ====== CHECK EMBEDDING CACHE ======
    embedding_key = _SimpleCache._hash(prompt)
    prompt_embedding = _embedding_cache.get(embedding_key)
    if not prompt_embedding:
        # Nếu không có cached embedding, generate và cache
        t_emb_start = time.time()
        print(f"[EMBEDDING] Generating for: {prompt[:30]}...")
        prompt_embedding = model.encode(prompt).tolist()
        _embedding_cache.set(embedding_key, prompt_embedding)
        print(f"[TIMING] Embedding generation: {time.time() - t_emb_start:.2f}s")
    else:
        print(f"[EMBEDDING] Using cached embedding for: {prompt[:30]}...")
    
    t_emb = time.time()
    print(np.array(prompt_embedding)[:10])
    print(f"Chiều dài vector: {len(prompt_embedding)}")

    # ====== TÌM CATEGORY ======
    t_cat_start = time.time()
    cat_results = index.query(
        vector=prompt_embedding,
        top_k=8,
        include_metadata=True,
        filter={"type": {"$eq": "category"}}
    )
    print(f"[TIMING] Pinecone category query: {time.time() - t_cat_start:.2f}s")
    
    cat_matches = cat_results.get("matches", [])
    print("\n====== CATEGORY MATCH DEBUG ======")
    for m in cat_matches:
        cat = m["metadata"].get("category", "")
        score = round(m.get("score", 0), 4)
        print(f"- {cat}  |  score: {score}")
    print("==================================\n")

    # ⚡ ƯU TIÊN CATEGORY TRÙNG TỪ KHÓA TRỰC TIẾP
    for m in cat_matches:
        cat_name = m["metadata"].get("category", "").lower()
        if cat_name in prompt.lower() or prompt.lower() in cat_name:
            m["score"] += 0.1  # boost 10%

    category_hit = None
    context_categories = []

    if cat_matches:
        best_match = max(cat_matches, key=lambda m: m.get("score", 0))
        top_score = best_match.get("score", 0)
        top_category = best_match["metadata"]["category"]

        if top_score >= 0.5:
            close_matches = [
                m for m in cat_matches if abs(m.get("score", 0) - top_score) < 0.05
            ]

            edu_keywords = [
                "ngành", "chương trình", "đào tạo", "học", "bằng", "công nhận",
                "học phí", "major", "course", "program", "degree"
            ]

            def keyword_overlap(cat_name, question):
                return sum(w.lower() in question.lower() for w in cat_name.split())

            def edu_boost(cat_name, question):
                return sum(kw in cat_name.lower() or kw in question.lower() for kw in edu_keywords)

            def category_priority(cat_name):
                return -cat_name.count('-') - len(cat_name.split()) * 0.01

            best_match = max(
                close_matches,
                key=lambda m: (
                    keyword_overlap(m["metadata"]["category"], prompt)
                    + edu_boost(m["metadata"]["category"], prompt)
                    + category_priority(m["metadata"]["category"])
                )
            )
            category_hit = best_match["metadata"]["category"]

            if "-" in category_hit:
                parent_name = category_hit.split("-")[0].strip()
                parent_match = next(
                    (m for m in cat_matches if m["metadata"]["category"].strip() == parent_name),
                    None
                )
                if parent_match and abs(parent_match["score"] - best_match["score"]) < 0.015:
                    print(f"[CATEGORY FIX] Parent '{parent_name}' promoted over subcategory '{category_hit}'.")
                    category_hit = parent_name

            context_categories = list({
                m["metadata"]["category"]
                for m in close_matches
                if m.get("score", 0) >= top_score - 0.03
            })

            print(f"[CATEGORY MATCH] Main: {category_hit} | Contexts: {context_categories}")

    # ====== CHUẨN BỊ CONTEXT CHI TIẾT ======
    all_details = []

    general_contexts = [
        "Các ngành và chuyên ngành tuyển sinh",
        "Các ngành học",
        "Ngành học",
        "Thông tin tuyển sinh tổng quan",
        "Tổng quan tuyển sinh",
        "Chương trình đào tạo"
    ]

    target_categories = [category_hit] + [
        c for c in context_categories
        if c != category_hit and c not in general_contexts
    ]

    for cat in target_categories:
        if not cat:
            continue
        detail_results = index.query(
            vector=prompt_embedding,
            top_k=15,
            include_metadata=True,
            filter={"type": {"$eq": "detail"}, "category": {"$eq": cat}}
        )
        for m in detail_results.get("matches", []):
            if m.get("score", 0) >= 0.3:
                all_details.append(m["metadata"].get("detail", ""))

    if all_details:
        context = "\n".join([f"- {d}" for d in set(all_details)])
    else:
        detail_results = index.query(
            vector=prompt_embedding,
            top_k=20,
            include_metadata=True,
            filter={"type": {"$eq": "detail"}}
        )
        matches = [m for m in detail_results.get("matches", []) if m.get("score", 0) >= 0.2]
        seen = set()
        context_parts = []
        for m in matches[:10]:
            meta = m.get("metadata", {})
            cat = meta.get("category", "")
            detail = meta.get("detail", "")
            if detail and detail not in seen:
                seen.add(detail)
                context_parts.append(f"{cat}: {detail}")
        context = "\n".join(context_parts) if context_parts else "Không có dữ liệu phù hợp."

    context = clean_context_text(context)

    # ====== GỢI Ý CATEGORY GẦN NHẤT ======
    next_suggestions = []
    if cat_matches:
        sorted_cats = sorted(cat_matches, key=lambda m: m.get("score", 0), reverse=True)
        next_suggestions = [
            m["metadata"]["category"]
            for m in sorted_cats
            if m["metadata"]["category"] != category_hit
        ][:3]

    # ====== LẤY HỘI THOẠI TRƯỚC ======
    conversation = conversations_collection().find_one({"_id": ObjectId(conversation_id)})
    msg_count = len(conversation.get("messages", [])) if conversation else 0
    user_name = conversation.get("user", {}).get("name", "Người dùng") if conversation else "Người dùng"

    # ----- DUY TRÌ NGỮ CẢNH & CÂU TIẾP NỐI -----
    last_bot_message = None
    recent_messages = []
    if conversation and conversation.get("messages"):
        msgs = conversation["messages"]
        recent_messages = msgs[-5:]
        for msg in reversed(msgs):
            if msg["role"] == "bot":
                last_bot_message = msg["text"]
                break

    continuation_keywords = ["yes", "yeah", "yep", "ok", "okay", "give me", "tell me more", "more", "please continue", "Có", "Tiếp tục", "Thêm", "Nói thêm", "Kể thêm"]
    if len(prompt.split()) <= 5 and any(k in prompt.lower() for k in continuation_keywords):
        if last_bot_message:
            prompt = f"(User is continuing previous topic)\nPrevious bot message: {last_bot_message}\nUser said: {prompt}"

    chat_history = "\n".join([
        f"{m['role'].capitalize()}: {m['text']}" for m in recent_messages
    ]) if recent_messages else ""

    combined_prompt = f"{chat_history}\nUser: {prompt}" if chat_history else prompt

    # ====== XÂY DỰNG PROMPT CHO GEMINI ======
    custom_prompt = build_admission_chat_prompt(user_name, context, combined_prompt, msg_count, user_lang)

    print("\n================ PROMPT SENT TO GEMINI ================")
    print(custom_prompt)
    print("========================================================\n")

    gemini_model = genai.GenerativeModel("gemma-3-27b-it")
    try:
        t_gemini_start = time.time()
        response = gemini_model.generate_content(custom_prompt)
        answer = getattr(response, "text", None) or "Xin lỗi, tôi chưa có câu trả lời."
        # Xóa các ký tự định dạng không cần thiết (**, *)
        answer = clean_response_formatting(answer)
        print(f"[TIMING] Gemini API call: {time.time() - t_gemini_start:.2f}s")
    except Exception as e:
        print(f"[AI Error] {e}")
        answer = "Lỗi khi gọi AI. Vui lòng thử lại."

    # ====== LƯU HỘI THOẠI ======
    now = datetime.now()
    messages = [
        {"role": "user", "text": prompt, "time": now},
        {"role": "bot", "text": answer, "time": now}
    ]
    if conversation:
        conversations_collection().update_one(
            {"_id": ObjectId(conversation_id)},
            {"$push": {"messages": {"$each": messages}}}
        )
    else:
        conversations_collection().insert_one({
            "_id": ObjectId(conversation_id),
            "user": {"name": user_name},
            "messages": messages
        })

    if is_unknown_answer(answer):
        create_notification_service({
            "message": "Bot không trả lời được câu hỏi",
            "conversationId": str(conversation_id),
            "messageText": prompt
        })

    response_data = {"answer": answer, "suggestions": next_suggestions}
    
    # ====== CACHE RESPONSE ======
    response_key = _SimpleCache._hash(prompt)
    _response_cache.set(response_key, response_data)
    
    t_end = time.time()
    print(f"\n[TIMING] ===== TOTAL TIME: {t_end - t_start:.2f}s =====\n")
    
    return response_data


def upsert_to_pinecone(doc):
    """Upsert category và detail vào Pinecone."""
    if not doc.get("is_active", False):
        print(f"[SKIP] {doc.get('category')} is locked, not uploading to Pinecone.")
        return

    category = doc.get("category", "")
    details = doc.get("details", [])
    if not isinstance(details, list):
        details = []

    vectors_to_upsert = []

    # Category vector
    cat_embedding = model.encode(f"Chủ đề: {category}. Mô tả chi tiết: {'; '.join(details[:3])}").tolist()
    vectors_to_upsert.append({
        "id": f"{doc['_id']}_category",
        "values": cat_embedding,
        "metadata": {
            "doc_id": str(doc["_id"]),
            "category": category,
            "type": "category"
        }
    })

    # Detail vectors
    for i, detail in enumerate(details):
        text = f"{category} {detail}"
        embedding = model.encode(text).tolist()
        vectors_to_upsert.append({
            "id": f"{doc['_id']}_{i}",
            "values": embedding,
            "metadata": {
                "doc_id": str(doc["_id"]),
                "category": category,
                "detail": detail,
                "type": "detail"
            }
        })

    index.upsert(vectors=vectors_to_upsert)
    print(f"[UPSERT] {len(vectors_to_upsert)} vectors uploaded for {category}.")


def delete_from_pinecone(doc_id):
    """Xóa toàn bộ vector của 1 document khỏi Pinecone."""
    try:
        results = index.query(vector=[0.0] * 1024, top_k=1000, include_metadata=True)
        matches = results.get("matches", [])
        ids_to_delete = [m["id"] for m in matches if m["metadata"].get("doc_id") == str(doc_id)]

        if ids_to_delete:
            index.delete(ids=ids_to_delete)
            print(f"[DELETE] Removed {len(ids_to_delete)} vectors for doc {doc_id}.")
        else:
            print(f"[DELETE] No vectors found for doc {doc_id}.")
    except Exception as e:
        print(f"[DELETE ERROR] {e}")
