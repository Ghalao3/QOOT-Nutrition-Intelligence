import base64
import math
import re
from pathlib import Path
from uuid import UUID, uuid4

from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    current_app,
    session,
    redirect,
    url_for
)

from app.services.ai_service import (
    get_ai_response,
    analyze_food_image,
    generate_grocery_list,
    extract_memories_from_text,
    format_user_context
)

from app.database.auth import create_user, authenticate_user
from app.database.db import (
    VALID_PERSONAS,
    create_conversation,
    conversation_exists,
    get_conversation_persona,
    set_conversation_persona,
    save_message,
    get_messages,
    list_conversations,
    rename_conversation,
    delete_conversation,
    get_user_profile,
    upsert_user_profile,
    list_memories,
    add_memory,
    delete_memory,
    list_grocery_items,
    add_grocery_items,
    toggle_grocery_item,
    delete_grocery_item,
    clear_checked_grocery_items,
    get_connection
)


main_bp = Blueprint("main", __name__)


def user_database_path():
    """Each account gets an isolated SQLite database for all existing app data."""
    user_id = session.get("user_id")
    if not user_id:
        return current_app.config["DATABASE"]
    if not is_valid_uuid(user_id):
        raise RuntimeError("Invalid authenticated user session.")
    user_dir = Path(current_app.instance_path) / "users"
    user_dir.mkdir(parents=True, exist_ok=True)
    path = user_dir / f"{user_id}.db"
    if not Path(path).exists():
        from app.database.db import init_db
        init_db(path)
    return str(path)


@main_bp.before_app_request
def require_login():
    if session.get("user_id") and not is_valid_uuid(session.get("user_id")):
        session.clear()
    if request.endpoint in {"main.login", "main.register", "main.logout", "static"}:
        return None
    if request.path.startswith("/static/"):
        return None
    if not session.get("user_id"):
        if request.path.startswith("/api/"):
            return jsonify({"error": "يجب تسجيل الدخول أولاً.", "login_required": True}), 401
        if request.path in {"/home", "/app", "/index", "/profile", "/chat", "/shopping-list", "/voice"}:
            return redirect(url_for("main.login"))
    return None


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        profile = get_user_profile(user_database_path())
        has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
        return redirect(url_for("main.home_dashboard" if has_profile else "main.health_profile"))
    error = None
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""
        if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            error = "أدخلي بريدًا إلكترونيًا صحيحًا."
        elif len(password) < 8 or len(password) > 1024:
            error = "يجب أن تكون كلمة المرور بين 8 و1024 حرفًا."
        elif password != confirm:
            error = "كلمتا المرور غير متطابقتين."
        else:
            try:
                user = create_user(current_app.config["AUTH_DATABASE"], str(uuid4()), email, password)
                session.clear()
                session["user_id"] = user["id"]
                session["user_email"] = user["email"]
                return redirect(url_for("main.health_profile"))
            except Exception:
                error = "هذا البريد مسجل بالفعل أو تعذر إنشاء الحساب."
    return render_template("auth.html", mode="register", error=error)


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        profile = get_user_profile(user_database_path())
        has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
        return redirect(url_for("main.home_dashboard" if has_profile else "main.health_profile"))
    error = None
    if request.method == "POST":
        user = authenticate_user(
            current_app.config["AUTH_DATABASE"],
            request.form.get("email", ""),
            request.form.get("password", "")
        )
        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["user_email"] = user["email"]
            profile = get_user_profile(user_database_path())
            has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
            return redirect(url_for("main.home_dashboard" if has_profile else "main.health_profile"))
        error = "البريد الإلكتروني أو كلمة المرور غير صحيحة."
    return render_template("auth.html", mode="login", error=error)


@main_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("main.login"))

MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_MIMES = {"image/jpeg", "image/png", "image/webp"}
VALID_LANGUAGES = ("ar", "en")


def is_valid_uuid(value):
    if not isinstance(value, str):
        return False
    try:
        UUID(value)
        return True
    except ValueError:
        return False


def parse_optional_int(value):
    if value in (None, ""):
        return None
    try:
        parsed = int(value)
        return parsed if parsed > 0 else None
    except (TypeError, ValueError):
        return None


def parse_optional_float(value):
    if value in (None, ""):
        return None
    try:
        parsed = float(value)
        return parsed if math.isfinite(parsed) and parsed > 0 else None
    except (TypeError, ValueError):
        return None


def normalize_language(value):
    return value if value in VALID_LANGUAGES else "ar"


def is_valid_image_bytes(raw_bytes):
    if len(raw_bytes) < 12:
        return False
    if raw_bytes.startswith(b"\xff\xd8\xff"):
        return True
    if raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WEBP":
        return True
    return False


def build_user_context(database_path):
    profile = get_user_profile(database_path)
    return format_user_context(profile, [])


@main_bp.route("/")
def home():
    return render_template("landing.html", logged_in=bool(session.get("user_id")))


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/shopping-list")
def shopping_list_page():
    return render_template("shopping.html")


@main_bp.route("/voice")
def voice_page():
    return render_template("voice.html")


@main_bp.route("/home")
def home_dashboard():
    profile = get_user_profile(user_database_path())
    has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
    if not has_profile:
        return redirect(url_for("main.health_profile"))
    return render_template("home.html", user_email=session.get("user_email", ""))


@main_bp.route("/chat")
def chat_page():
    return redirect(url_for("main.app_workspace"))


@main_bp.route("/profile")
def health_profile():
    profile = get_user_profile(user_database_path())
    has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
    return render_template("profile.html", required_profile=not has_profile, user_email=session.get("user_email", ""))


@main_bp.route("/app")
@main_bp.route("/index")
def app_workspace():
    profile = get_user_profile(user_database_path())
    has_profile = any(profile.get(key) not in (None, "") for key in ("age", "height_cm", "weight_kg", "gender"))
    if not has_profile:
        return redirect(url_for("main.health_profile"))
    return render_template("index.html", user_email=session.get("user_email", ""))


@main_bp.route("/api/conversations", methods=["GET"])
def get_conversations():
    conversations = list_conversations(user_database_path())
    return jsonify({
        "conversations": conversations
    })


@main_bp.route("/api/conversations", methods=["POST"])
def new_conversation():

    data = request.get_json(silent=True) or {}
    persona = data.get("persona", "detailed")
    if persona not in VALID_PERSONAS:
        persona = "detailed"

    conversation_id = str(uuid4())

    create_conversation(
        user_database_path(),
        conversation_id,
        persona=persona
    )

    return jsonify({
        "conversation_id": conversation_id,
        "persona": persona
    })


@main_bp.route(
    "/api/conversations/<conversation_id>/messages",
    methods=["GET"]
)
def load_conversation(conversation_id):

    if not is_valid_uuid(conversation_id):
        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    database_path = user_database_path()

    if not conversation_exists(database_path, conversation_id):
        return jsonify({
            "error": "Conversation not found."
        }), 404

    messages = get_messages(database_path, conversation_id)
    persona = get_conversation_persona(database_path, conversation_id)

    return jsonify({
        "messages": messages,
        "persona": persona
    })


@main_bp.route(
    "/api/conversations/<conversation_id>",
    methods=["PATCH"]
)
def update_conversation_title(conversation_id):

    if not is_valid_uuid(conversation_id):
        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    data = request.get_json(silent=True) or {}
    new_title = data.get("title")

    if not isinstance(new_title, str) or not new_title.strip():
        return jsonify({
            "error": "Title cannot be empty."
        }), 400

    new_title = new_title.strip()

    if len(new_title) > 120:
        return jsonify({
            "error": "Title is too long."
        }), 400

    updated = rename_conversation(
        user_database_path(),
        conversation_id,
        new_title
    )

    if not updated:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    return jsonify({
        "conversation_id": conversation_id,
        "title": new_title
    })


@main_bp.route(
    "/api/conversations/<conversation_id>/persona",
    methods=["PATCH"]
)
def update_conversation_persona(conversation_id):

    if not is_valid_uuid(conversation_id):
        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    data = request.get_json(silent=True) or {}
    persona = data.get("persona")

    if persona not in VALID_PERSONAS:
        return jsonify({
            "error": "Invalid persona."
        }), 400

    updated = set_conversation_persona(
        user_database_path(),
        conversation_id,
        persona
    )

    if not updated:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    return jsonify({
        "conversation_id": conversation_id,
        "persona": persona
    })


@main_bp.route(
    "/api/conversations/<conversation_id>",
    methods=["DELETE"]
)
def remove_conversation(conversation_id):

    if not is_valid_uuid(conversation_id):
        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    deleted = delete_conversation(
        user_database_path(),
        conversation_id
    )

    if not deleted:
        return jsonify({
            "error": "Conversation not found."
        }), 404

    return jsonify({
        "deleted": True,
        "conversation_id": conversation_id
    })


@main_bp.route("/api/profile", methods=["GET"])
def get_profile():
    profile = get_user_profile(user_database_path())
    return jsonify({
        "profile": profile
    })


@main_bp.route("/api/profile", methods=["PUT"])
def save_profile():
    data = request.get_json(silent=True) or {}

    profile_data = {
        "age": parse_optional_int(data.get("age")),
        "gender": str(data.get("gender") or "").strip()[:30],
        "height_cm": parse_optional_float(data.get("height_cm")),
        "weight_kg": parse_optional_float(data.get("weight_kg")),
        "goal": str(data.get("goal") or "").strip()[:200],
        "conditions": str(data.get("conditions") or "").strip()[:300],
        "allergies": str(data.get("allergies") or "").strip()[:300],
        "medications": str(data.get("medications") or "").strip()[:300],
        "dietary_preferences": str(data.get("dietary_preferences") or "").strip()[:300]
    }

    if not all((profile_data["age"], profile_data["gender"], profile_data["height_cm"], profile_data["weight_kg"])):
        return jsonify({"error": "يرجى إدخال العمر والجنس والطول والوزن لإكمال الملف الصحي."}), 400
    if not (1 <= profile_data["age"] <= 120):
        return jsonify({"error": "العمر خارج النطاق المسموح."}), 400
    if not (40 <= profile_data["height_cm"] <= 250):
        return jsonify({"error": "الطول خارج النطاق المسموح."}), 400
    if not (10 <= profile_data["weight_kg"] <= 400):
        return jsonify({"error": "الوزن خارج النطاق المسموح."}), 400
    if profile_data["gender"] not in {"ذكر", "أنثى"}:
        return jsonify({"error": "يرجى اختيار الجنس من القائمة."}), 400

    database_path = user_database_path()
    upsert_user_profile(database_path, profile_data)

    return jsonify({
        "profile": get_user_profile(database_path)
    })




@main_bp.route("/api/profile/confirm-fact", methods=["POST"])
def confirm_profile_fact():
    data = request.get_json(silent=True) or {}
    field = data.get("field")
    value = str(data.get("value") or "").strip()[:300]
    allowed = {"conditions", "allergies", "medications", "goal", "dietary_preferences"}
    if field not in allowed or not value:
        return jsonify({"error": "Invalid profile information."}), 400
    database_path = user_database_path()
    profile = get_user_profile(database_path)
    current = str(profile.get(field) or "").strip()
    existing = [part.strip() for part in re.split(r"[,،;\n]", current) if part.strip()]
    if value.casefold() not in {part.casefold() for part in existing}:
        existing.append(value)
    profile[field] = "، ".join(existing)
    upsert_user_profile(database_path, profile)
    return jsonify({"saved": True, "profile": get_user_profile(database_path)})


@main_bp.route("/api/memories", methods=["GET"])
def get_memories():
    memories = list_memories(user_database_path())
    return jsonify({
        "memories": memories
    })


@main_bp.route("/api/memories", methods=["POST"])
def create_memory():
    data = request.get_json(silent=True) or {}
    fact = data.get("fact")
    category = str(data.get("category") or "general").strip()[:40]

    if not isinstance(fact, str) or not fact.strip():
        return jsonify({
            "error": "Memory fact cannot be empty."
        }), 400

    memory = add_memory(
        user_database_path(),
        fact.strip()[:250],
        category=category or "general"
    )

    return jsonify({
        "memory": memory
    }), 201


@main_bp.route("/api/memories/<int:memory_id>", methods=["DELETE"])
def remove_memory(memory_id):
    deleted = delete_memory(user_database_path(), memory_id)

    if not deleted:
        return jsonify({
            "error": "Memory not found."
        }), 404

    return jsonify({
        "deleted": True,
        "memory_id": memory_id
    })


@main_bp.route("/api/tools/food-swap", methods=["POST"])
def smart_food_swap():
    data = request.get_json(silent=True) or {}
    food = data.get("food")
    conversation_id = data.get("conversation_id")
    language = normalize_language(data.get("language"))

    if not isinstance(food, str) or not food.strip():
        return jsonify({"error": "Food input cannot be empty."}), 400

    food = food.strip()[:500]
    database_path = user_database_path()
    user_context = build_user_context(database_path)

    persona = "detailed"
    label = "Smart swaps for" if language == "en" else "بدائل ذكية لـ"
    if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
        persona = get_conversation_persona(database_path, conversation_id)
        save_message(database_path, conversation_id, "user", f"{label}: {food}")

    prompt_text = (
        f"Suggest healthy smart food swaps for: {food}"
        if language == "en"
        else f"اقترح بدائل غذائية صحية وذكية لـ: {food}"
    )

    try:
        answer = get_ai_response(
            [{"role": "user", "content": prompt_text}],
            persona=persona,
            user_context=user_context,
            task_mode="food_swap",
            language=language
        )

        if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
            save_message(database_path, conversation_id, "assistant", answer)

        return jsonify({"response": answer})

    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503


@main_bp.route("/api/tools/meal-score", methods=["POST"])
def meal_compatibility_score():
    data = request.get_json(silent=True) or {}
    meal = data.get("meal")
    conversation_id = data.get("conversation_id")
    language = normalize_language(data.get("language"))

    if not isinstance(meal, str) or not meal.strip():
        return jsonify({"error": "Meal description cannot be empty."}), 400

    meal = meal.strip()[:1000]
    database_path = user_database_path()
    user_context = build_user_context(database_path)

    persona = "detailed"
    label = "Meal compatibility score" if language == "en" else "تقييم توافق الوجبة"
    if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
        persona = get_conversation_persona(database_path, conversation_id)
        save_message(database_path, conversation_id, "user", f"{label}: {meal}")

    prompt_text = (
        f"Evaluate how compatible this meal is with my health profile: {meal}"
        if language == "en"
        else f"قيّم مدى توافق هذه الوجبة مع ملفي الصحي: {meal}"
    )

    try:
        answer = get_ai_response(
            [{"role": "user", "content": prompt_text}],
            persona=persona,
            user_context=user_context,
            task_mode="meal_score",
            language=language
        )

        if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
            save_message(database_path, conversation_id, "assistant", answer)

        return jsonify({"response": answer})

    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503


@main_bp.route("/api/tools/vision", methods=["POST"])
def vision_analysis():
    image_file = request.files.get("image")
    mode = request.form.get("mode", "")
    notes = (request.form.get("notes") or "").strip()[:400]
    conversation_id = request.form.get("conversation_id")
    language = normalize_language(request.form.get("language"))

    if mode not in ("label_scanner", "fridge_to_meal", "food_image_question"):
        return jsonify({"error": "Invalid vision mode."}), 400

    if not image_file or not image_file.filename:
        return jsonify({"error": "Please upload an image file."}), 400

    ext = Path(image_file.filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        return jsonify({"error": "Unsupported image extension. Use JPG, PNG, or WEBP."}), 400

    if image_file.mimetype and image_file.mimetype not in ALLOWED_IMAGE_MIMES:
        return jsonify({"error": "Unsupported image MIME type."}), 400

    raw_bytes = image_file.read(MAX_IMAGE_BYTES + 1)
    if len(raw_bytes) > MAX_IMAGE_BYTES:
        return jsonify({"error": "Image size exceeds 5 MB limit."}), 400

    if not is_valid_image_bytes(raw_bytes):
        return jsonify({"error": "Invalid or corrupted image file."}), 400

    image_b64 = base64.b64encode(raw_bytes).decode("ascii")
    database_path = user_database_path()
    user_context = build_user_context(database_path)

    persona = "detailed"
    if mode == "label_scanner":
        user_msg = "Nutrition Label Scan" if language == "en" else "فحص ملصق غذائي"
    elif mode == "fridge_to_meal":
        user_msg = "Fridge-to-Meal" if language == "en" else "تحليل مكونات الثلاجة"
    else:
        user_msg = "Image question" if language == "en" else "سؤال حول صورة"
    if notes:
        user_msg = f"{user_msg}: {notes}"

    if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
        persona = get_conversation_persona(database_path, conversation_id)
        save_message(database_path, conversation_id, "user", user_msg)

    try:
        answer = analyze_food_image(
            image_b64=image_b64,
            mode=mode,
            notes=notes,
            persona=persona,
            user_context=user_context,
            language=language
        )

        if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
            save_message(database_path, conversation_id, "assistant", answer)

        return jsonify({"response": answer})

    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503


@main_bp.route("/api/grocery", methods=["GET"])
def get_grocery_list():
    items = list_grocery_items(user_database_path())
    return jsonify({"items": items})


@main_bp.route("/api/grocery", methods=["POST"])
def add_grocery_item_route():
    data = request.get_json(silent=True) or {}
    item_name = data.get("item_name")
    category = data.get("category", "عام")
    quantity = data.get("quantity", "")

    if not isinstance(item_name, str) or not item_name.strip():
        return jsonify({"error": "Item name cannot be empty."}), 400
    if len(item_name.strip()) > 120:
        return jsonify({"error": "Item name is too long."}), 400
    if not isinstance(category, str) or len(category) > 40:
        return jsonify({"error": "Invalid item category."}), 400
    if not isinstance(quantity, str) or len(quantity) > 60:
        return jsonify({"error": "Invalid item quantity."}), 400

    database_path = user_database_path()
    added = add_grocery_items(database_path, [{
        "item_name": item_name.strip(),
        "category": category.strip() or "عام",
        "quantity": quantity.strip()
    }])

    return jsonify({
        "added": added,
        "items": list_grocery_items(database_path)
    }), 201


@main_bp.route("/api/grocery/generate", methods=["POST"])
def generate_grocery_route():
    data = request.get_json(silent=True) or {}
    request_text = str(data.get("prompt") or "").strip()[:400]
    language = normalize_language(data.get("language"))

    database_path = user_database_path()
    user_context = build_user_context(database_path)

    try:
        generated_items = generate_grocery_list(
            request_text=request_text,
            user_context=user_context,
            language=language
        )
        added = add_grocery_items(database_path, generated_items)
        conversation_id = data.get("conversation_id")
        if is_valid_uuid(conversation_id) and conversation_exists(database_path, conversation_id):
            if request_text:
                save_message(database_path, conversation_id, "user", request_text)
            item_names = [str(item.get("item_name") or "").strip() for item in generated_items if item.get("item_name")]
            if language == "en":
                summary = "Shopping list updated: " + ", ".join(item_names[:30])
            else:
                summary = "تم تحديث قائمة التسوق: " + "، ".join(item_names[:30])
            save_message(database_path, conversation_id, "assistant", summary)
        return jsonify({
            "added": added,
            "items": list_grocery_items(database_path)
        })
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503


@main_bp.route("/api/grocery/<int:item_id>", methods=["PATCH"])
def toggle_grocery_route(item_id):
    data = request.get_json(silent=True) or {}
    if "item_name" in data:
        item_name = str(data.get("item_name") or "").strip()[:120]
        if not item_name:
            return jsonify({"error": "Item name cannot be empty."}), 400
        with get_connection(user_database_path()) as conn:
            cursor = conn.execute("UPDATE grocery_items SET item_name = ?, quantity = ? WHERE id = ?", (item_name, str(data.get("quantity") or "")[:60], item_id))
        if not cursor.rowcount:
            return jsonify({"error": "Item not found."}), 404
        return jsonify({"updated": True, "id": item_id})
    is_checked_value = data.get("is_checked", False)
    if not isinstance(is_checked_value, bool):
        return jsonify({"error": "Invalid checked state."}), 400
    is_checked = is_checked_value
    updated = toggle_grocery_item(user_database_path(), item_id, is_checked)
    if not updated:
        return jsonify({"error": "Item not found."}), 404
    return jsonify({"updated": True, "id": item_id, "is_checked": is_checked})


@main_bp.route("/api/grocery/<int:item_id>", methods=["DELETE"])
def delete_grocery_route(item_id):
    deleted = delete_grocery_item(user_database_path(), item_id)
    if not deleted:
        return jsonify({"error": "Item not found."}), 404

    return jsonify({"deleted": True, "id": item_id})


@main_bp.route("/api/grocery/checked", methods=["DELETE"])
def clear_checked_grocery_route():
    week_start = (request.args.get("week_start") or "").strip()
    if week_start and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", week_start):
        return jsonify({"error": "Invalid week start date."}), 400
    removed = clear_checked_grocery_items(user_database_path(), week_start or None)
    return jsonify({"removed": removed})


@main_bp.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    conversation_id = data.get("conversation_id")
    message = data.get("message")
    requested_persona = data.get("persona")
    language = normalize_language(data.get("language"))

    if not is_valid_uuid(conversation_id):
        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    message = message.strip()

    if len(message) > 2000:
        return jsonify({
            "error": "Message is too long."
        }), 400

    database_path = user_database_path()

    if not conversation_exists(database_path, conversation_id):
        return jsonify({
            "error": "Conversation not found."
        }), 404

    if requested_persona in VALID_PERSONAS:
        set_conversation_persona(database_path, conversation_id, requested_persona)
        persona = requested_persona
    else:
        persona = get_conversation_persona(database_path, conversation_id)

    shopping_match = re.match(r"^(?:أضف|اضف|أضيف|ضيف)\s+(?:إلى|الى)\s+(?:قائمة\s+التسوق|مشترياتي)\s*[:：]?\s*(.+)$|^(?:add|add these)\s+(?:to\s+)?(?:my\s+)?(?:shopping\s+list|groceries)\s*[:：]?\s*(.+)$", message, re.IGNORECASE)
    if shopping_match:
        raw_items = next((part for part in shopping_match.groups() if part), "")
        item_names = [part.strip(" .،؛") for part in re.split(r"[,،؛\n]|\s+و\s+", raw_items) if part.strip(" .،؛")]
        save_message(database_path, conversation_id, "user", message)
        added = add_grocery_items(database_path, [{"item_name": item} for item in item_names[:20]])
        summary = (f"Added {added} item(s) to your shopping list." if language == "en" else f"تمت إضافة {added} عنصر/عناصر إلى قائمة التسوق.")
        save_message(database_path, conversation_id, "assistant", summary)
        return jsonify({"response": summary, "conversation_id": conversation_id, "shopping_items_added": added})

    save_message(
        database_path,
        conversation_id,
        "user",
        message
    )

    history = get_messages(
        database_path,
        conversation_id
    )

    ai_messages = [
        {
            "role": item["role"],
            "content": item["content"]
        }
        for item in history[-20:]
    ]

    user_context = build_user_context(database_path)

    try:

        answer = get_ai_response(
            ai_messages,
            persona=persona,
            user_context=user_context,
            language=language
        )

        save_message(
            database_path,
            conversation_id,
            "assistant",
            answer
        )

        return jsonify({
            "response": answer,
            "conversation_id": conversation_id,
            "persona": persona
        })

    except RuntimeError as error:

        return jsonify({
            "error": str(error)
        }), 503