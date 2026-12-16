

const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");
const sendButton = document.getElementById("send-button");
const micButton = document.getElementById("mic-button");
const statusText = document.getElementById("status");
const conversationsList = document.getElementById("conversations-list");
const newChatButton = document.getElementById("new-chat-button");
const sidebar = document.getElementById("sidebar");
const toggleSidebarButton = document.getElementById("toggle-sidebar-button");
const languageSelect = document.getElementById("language-select");

// Image inputs
const chatImageInput = document.getElementById("chat-image-input");
const chatCameraInput = document.getElementById("chat-camera-input");
const attachImageButton = document.getElementById("attach-image-button");
const captureImageButton = document.getElementById("capture-image-button");

let conversationId = null;

let currentLanguage =
    (localStorage.getItem("qoot_language") ||
        localStorage.getItem("nutribot_language")) === "en"
        ? "en"
        : "ar";

let selectedImageFile = null;

const I18N = {
    ar: {
        dir: "rtl",
        sidebarTitle: "المحادثات الأخيرة",
        newChat: "محادثة جديدة",
        languageLabel: "اللغة:",
        inputPlaceholder: "اكتب أو تحدث سؤالك هنا...",
        sendBtn: "إرسال",
        micTitle: "تحدث بالصوت",
        welcome: "مرحبا! أنا قوت.\nكيف يمكنني مساعدتك اليوم؟",
        preparing: "جاري تجهيز المحادثة...",
        prepareError: "تعذر تجهيز المحادثة أعد تحميل الصفحة",
        thinking: "قوت يفكر...",
        analyzing: "قوت يحلل الطلب...",
        analyzingImage: "جاري تحليل الصورة...",
        errorPrefix: "حدث خطأ: ",
        requestFailed: "تعذر تنفيذ الطلب",
        createError: "تعذر إنشاء المحادثة",
        loadError: "تعذر تحميل المحادثة",
        renamePrompt: "أدخل اسما جديدا للمحادثة:",
        deleteConfirm: "هل تريد حذف هذه المحادثة؟",
        renameTitle: "إعادة تسمية المحادثة",
        deleteTitle: "حذف المحادثة",
        swapPrompt: "اكتب اسم الطعام أو الرغبة الغذائية لاقتراح بدائل صحية:",
        swapPrefix: "بدائل ذكية لـ",
        scorePrompt: "صف وجبتك الحالية لتقييم توافقها مع ملفك الصحي:",
        scorePrefix: "تقييم توافق الوجبة",
        invalidImage: "يرجى اختيار صورة بصيغة JPG أو PNG أو WEBP",
        imageReady: "تم اختيار الصورة: ",
        imageRequired: "يرجى اختيار صورة أولا",
        imageAlt: "صورة مرفقة",
        analyzeImagePrompt: "يرجى تحليل هذه الصورة",
        done: "تم تنفيذ طلبك",
        cameraUnsupported: "الكاميرا غير مدعومة أو أن الصفحة ليست ضمن اتصال آمن HTTPS أو localhost",
        cameraPermission: "يرجى السماح للمتصفح باستخدام الكاميرا",
        cameraNotFound: "لم يتم العثور على كاميرا متصلة بالجهاز",
        cameraError: "تعذر تشغيل الكاميرا تأكدي من إعدادات الكاميرا في المتصفح",
        cameraNotReady: "الكاميرا غير جاهزة بعد",
        captureError: "تعذر التقاط الصورة",
        photoCaptured: "تم التقاط الصورة بنجاح اضغطي إرسال لتحليلها"
    },

    en: {
        dir: "ltr",
        sidebarTitle: "Recent conversations",
        newChat: "New chat",
        languageLabel: "Language:",
        inputPlaceholder: "Type or speak your question...",
        sendBtn: "Send",
        micTitle: "Voice input",
        welcome: "Hello! I'm QOOT.\nHow can I help you today?",
        preparing: "Preparing conversation...",
        prepareError: "Could not initialize chat. Please reload the page.",
        thinking: "QOOT is thinking...",
        analyzing: "QOOT is analyzing your request...",
        analyzingImage: "Analyzing image...",
        errorPrefix: "Error: ",
        requestFailed: "Unable to complete the request.",
        createError: "Could not create conversation.",
        loadError: "Could not load conversation.",
        renamePrompt: "Enter a new conversation title:",
        deleteConfirm: "Do you want to delete this conversation?",
        renameTitle: "Rename conversation",
        deleteTitle: "Delete conversation",
        swapPrompt: "Enter a food or craving to get healthier alternatives:",
        swapPrefix: "Smart alternatives for",
        scorePrompt: "Describe your current meal to evaluate its compatibility with your health profile:",
        scorePrefix: "Meal compatibility score",
        invalidImage: "Please select a JPG, PNG, or WEBP image.",
        imageReady: "Image selected: ",
        imageRequired: "Please select an image first.",
        imageAlt: "Uploaded image",
        analyzeImagePrompt: "Please analyze this image.",
        done: "Your request has been completed.",
        cameraUnsupported: "Camera access is not supported or the page is not using a secure connection (HTTPS or localhost).",
        cameraPermission: "Please allow your browser to access the camera.",
        cameraNotFound: "No camera connected to this device was found.",
        cameraError: "Unable to start the camera. Please check your browser camera settings.",
        cameraNotReady: "The camera is not ready yet.",
        captureError: "Unable to capture the photo.",
        photoCaptured: "Photo captured successfully. Press Send to analyze it."
    }
};


function t(key) {
    return I18N[currentLanguage][key] ?? key;
}


// --------------------------------------------------
// Language
// --------------------------------------------------

function applyLanguage(lang) {
    currentLanguage = lang === "en" ? "en" : "ar";

    localStorage.setItem("qoot_language", currentLanguage);
    localStorage.setItem("nutribot_language", currentLanguage);

    if (languageSelect) {
        languageSelect.value = currentLanguage;
    }

    document.documentElement.lang = currentLanguage;
    document.documentElement.dir = t("dir");

    const sidebarTitle = document.getElementById("sidebar-title");

    if (sidebarTitle) {
        sidebarTitle.textContent = t("sidebarTitle");
    }

    const newChatLabel = newChatButton?.querySelector("[data-ar]");

    if (newChatLabel) {
        newChatLabel.textContent = t("newChat");
    }

    document.querySelectorAll("[data-ar][data-en]").forEach((element) => {
        const value = currentLanguage === "en"
            ? element.dataset.en
            : element.dataset.ar;

        if (value !== undefined) {
            element.textContent = value;
        }
    });

    const languageLabel = document.getElementById("language-label");

    if (languageLabel) {
        languageLabel.textContent = t("languageLabel");
    }

    if (userInput) {
        userInput.placeholder = t("inputPlaceholder");
    }

    if (micButton) {
        micButton.title = t("micTitle");
        micButton.setAttribute("aria-label", t("micTitle"));
    }

    const sendLabel = sendButton?.querySelector("[data-ar]");

    if (sendLabel) {
        sendLabel.textContent = t("sendBtn");
    }
}


// --------------------------------------------------
// Markdown and message rendering
// --------------------------------------------------

function escapeHtml(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}


function formatInlineMarkdown(text) {
    let formatted = escapeHtml(text);

    formatted = formatted.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    formatted = formatted.replace(/__(.+?)__/g, "<strong>$1</strong>");
    formatted = formatted.replace(/\*(.+?)\*/g, "<em>$1</em>");
    formatted = formatted.replace(/`([^`]+)`/g, "<code>$1</code>");

    return formatted;
}


function renderMarkdown(text) {
    const lines = text.split(/\r?\n/);
    const htmlParts = [];

    let listType = null;

    function closeList() {
        if (listType) {
            htmlParts.push(`</${listType}>`);
            listType = null;
        }
    }

    for (const rawLine of lines) {
        const line = rawLine.trim();

        if (!line) {
            closeList();
            continue;
        }

        const ulMatch = line.match(/^[-*•]\s+(.+)$/);
        const olMatch = line.match(/^\d+[.)]\s+(.+)$/);
        const headingMatch = line.match(/^#{1,4}\s+(.+)$/);

        if (ulMatch) {
            if (listType !== "ul") {
                closeList();
                listType = "ul";
                htmlParts.push("<ul>");
            }

            htmlParts.push(`<li>${formatInlineMarkdown(ulMatch[1])}</li>`);

        } else if (olMatch) {
            if (listType !== "ol") {
                closeList();
                listType = "ol";
                htmlParts.push("<ol>");
            }

            htmlParts.push(`<li>${formatInlineMarkdown(olMatch[1])}</li>`);

        } else if (headingMatch) {
            closeList();

            htmlParts.push(
                `<p><strong>${formatInlineMarkdown(headingMatch[1])}</strong></p>`
            );

        } else {
            closeList();
            htmlParts.push(`<p>${formatInlineMarkdown(line)}</p>`);
        }
    }

    closeList();

    return htmlParts.join("");
}


function addMessage(role, content, imageUrl = null) {
    const message = document.createElement("div");
    message.className = `message ${role}`;

    if (role === "assistant") {
        message.innerHTML = renderMarkdown(content);

    } else {
        message.textContent = content;

        if (imageUrl) {
            const img = document.createElement("img");

            img.src = imageUrl;
            img.alt = t("imageAlt");
            img.className = "chat-image";

            message.appendChild(img);
        }
    }

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
}


function showWelcomeMessage() {
    chatBox.innerHTML = `
        <div class="welcome-screen">
            <h1 data-ar="مرحبا بك في قوت" data-en="Welcome to QOOT">
                مرحبا بك في قوت
            </h1>

            <h2 data-ar="ما الذي تود معرفته اليوم؟"
                data-en="What would you like to know today?">
                ما الذي تود معرفته اليوم؟
            </h2>

            <p
                data-ar="ابدأ بسؤال غذائي أو استكشف إحدى الأدوات لمساعدتك على اتخاذ خيارات أوضح"
                data-en="Start with a nutrition question or explore a tool to help you make clearer choices">
                ابدأ بسؤال غذائي أو استكشف إحدى الأدوات لمساعدتك على اتخاذ خيارات أوضح
            </p>
        </div>
    `;

    applyLanguage(currentLanguage);
}


// --------------------------------------------------
// Voice
// --------------------------------------------------

micButton?.addEventListener("click", () => {
    window.location.href = "/voice";
});


// --------------------------------------------------
// Conversations
// --------------------------------------------------

async function refreshConversationsList() {
    const response = await fetch("/api/conversations");

    if (!response.ok) return;

    const data = await response.json();

    conversationsList.innerHTML = "";

    const historyCount = document.getElementById("history-count");

    if (historyCount) {
        historyCount.textContent = String(
            data.conversations.length
        ).padStart(2, "0");
    }

    for (const conv of data.conversations) {
        const li = document.createElement("li");

        li.className = "conversation-item";

        if (conv.id === conversationId) {
            li.classList.add("active");
        }

        const titleSpan = document.createElement("span");

        titleSpan.className = "conversation-title";
        titleSpan.textContent = conv.title;
        titleSpan.title = conv.title;

        const actionsDiv = document.createElement("div");

        actionsDiv.className = "conversation-actions";

        const renameBtn = document.createElement("button");

        renameBtn.type = "button";
        renameBtn.className = "icon-button";
        renameBtn.textContent = "✎";
        renameBtn.title = t("renameTitle");
        renameBtn.setAttribute("aria-label", t("renameTitle"));

        renameBtn.addEventListener("click", async (event) => {
            event.stopPropagation();

            const newTitle = prompt(t("renamePrompt"), conv.title);

            if (!newTitle || !newTitle.trim()) return;

            const res = await fetch(
                `/api/conversations/${encodeURIComponent(conv.id)}`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        title: newTitle.trim()
                    })
                }
            );

            if (res.ok) {
                await refreshConversationsList();
            }
        });

        const deleteBtn = document.createElement("button");

        deleteBtn.type = "button";
        deleteBtn.className = "icon-button";
        deleteBtn.textContent = "✕";
        deleteBtn.title = t("deleteTitle");
        deleteBtn.setAttribute("aria-label", t("deleteTitle"));

        deleteBtn.addEventListener("click", async (event) => {
            event.stopPropagation();

            if (!confirm(t("deleteConfirm"))) return;

            const res = await fetch(
                `/api/conversations/${encodeURIComponent(conv.id)}`,
                {
                    method: "DELETE"
                }
            );

            if (!res.ok) return;

            if (conv.id === conversationId) {
                conversationId = null;

                localStorage.removeItem("nutribot_conversation_id");
                localStorage.removeItem("qoot_conversation_id");

                chatBox.innerHTML = "";

                showWelcomeMessage();

                await refreshConversationsList();

            } else {
                await refreshConversationsList();
            }
        });

        actionsDiv.appendChild(renameBtn);
        actionsDiv.appendChild(deleteBtn);

        li.appendChild(titleSpan);
        li.appendChild(actionsDiv);

        li.addEventListener("click", async () => {
            if (conv.id === conversationId) return;

            await loadConversation(conv.id);

            sidebar.classList.remove("open");
        });

        conversationsList.appendChild(li);
    }
}


async function createConversation() {
    const response = await fetch("/api/conversations", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({})
    });

    if (!response.ok) {
        throw new Error(t("createError"));
    }

    const data = await response.json();

    conversationId = data.conversation_id;

    localStorage.setItem("nutribot_conversation_id", conversationId);
    localStorage.setItem("qoot_conversation_id", conversationId);

    showWelcomeMessage();

    await refreshConversationsList();
}


async function loadConversation(id) {
    const response = await fetch(
        `/api/conversations/${encodeURIComponent(id)}/messages`
    );

    if (!response.ok) {
        throw new Error(t("loadError"));
    }

    const data = await response.json();

    conversationId = id;

    localStorage.setItem("nutribot_conversation_id", conversationId);
    localStorage.setItem("qoot_conversation_id", conversationId);

    if (data.messages.length) {
        chatBox.innerHTML = "";

        data.messages.forEach(message => {
            addMessage(message.role, message.content);
        });

    } else {
        showWelcomeMessage();
    }

    await refreshConversationsList();
}


// --------------------------------------------------
// Initialize chat
// --------------------------------------------------

async function initializeChat() {
    applyLanguage(currentLanguage);

    const params = new URLSearchParams(window.location.search);

    const isNewDraft = params.get("new") === "1";

    if (isNewDraft) {
        localStorage.removeItem("qoot_conversation_id");
        localStorage.removeItem("nutribot_conversation_id");
    }

    const savedId = isNewDraft
        ? null
        : (
            localStorage.getItem("qoot_conversation_id") ||
            localStorage.getItem("nutribot_conversation_id")
        );

    try {
        if (savedId) {
            await loadConversation(savedId);

        } else {
            conversationId = null;

            showWelcomeMessage();

            await refreshConversationsList();
        }

        const starterPrompt = params.get("prompt");

        if (starterPrompt) {
            userInput.value = starterPrompt;
            userInput.focus();
        }

        const shell = document.querySelector(".workspace-shell");

        if (shell) {
            shell.classList.add("sidebar-collapsed");
            sidebar.classList.remove("open");
        }

    } catch (error) {
        conversationId = null;

        localStorage.removeItem("qoot_conversation_id");
        localStorage.removeItem("nutribot_conversation_id");

        showWelcomeMessage();

        statusText.textContent = t("prepareError");
    }
}


// --------------------------------------------------
// Language selector
// --------------------------------------------------

languageSelect?.addEventListener("change", () => {
    applyLanguage(languageSelect.value);

    if (
        chatBox.children.length === 1 &&
        chatBox.firstElementChild.classList.contains("assistant")
    ) {
        showWelcomeMessage();
    }

    refreshConversationsList();
});


// --------------------------------------------------
// New conversation
// --------------------------------------------------

newChatButton?.addEventListener("click", (event) => {
    event.preventDefault();

    conversationId = null;

    localStorage.removeItem("nutribot_conversation_id");
    localStorage.removeItem("qoot_conversation_id");

    chatBox.innerHTML = "";

    showWelcomeMessage();

    statusText.textContent = "";

    sidebar.classList.remove("open");

    userInput.focus();
});


// --------------------------------------------------
// Sidebar
// --------------------------------------------------

toggleSidebarButton?.addEventListener("click", () => {
    if (window.matchMedia("(max-width: 900px)").matches) {
        sidebar.classList.toggle("open");

    } else {
        document
            .querySelector(".workspace-shell")
            .classList.toggle("sidebar-collapsed");
    }
});


// --------------------------------------------------
// Nutrition intent detection
// --------------------------------------------------

function detectNutritionIntent(message) {
    const value = message
        .toLowerCase()
        .replace(/[\u064B-\u065F\u0670]/g, "");

    if (/(بدائل|بديل|استبدل|food\s*swap|alternatives|substitute)/i.test(value)) {
        return "food";
    }

    if (/(ملصق\s*غذائي|الملصق|nutrition\s*label|food\s*label)/i.test(value)) {
        return "label";
    }

    if (/(قيم|تقييم|توافق|مناسب|مناسبة|تناسب\s*حالتي|meal\s*(score|compatibility)|assess\s*this\s*meal)/i.test(value)) {
        return "meal";
    }

    if (/(الثلاجة|ثلاجتي|مكونات|المكونات\s*المتوفرة|وجبة\s*من|fridge|ingredients\s*i\s*have|make\s*a\s*meal)/i.test(value)) {
        return "fridge";
    }

    return "chat";
}


// --------------------------------------------------
// Image selection and camera
// --------------------------------------------------

function handleSelectedChatImage(event) {
    const file = event.target.files?.[0];

    if (!file) return;

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ];

    const allowedExtensions = /\.(jpg|jpeg|png|webp)$/i;

    const validType = allowedTypes.includes(file.type);
    const validExtension = allowedExtensions.test(file.name);

    if (!validType && !validExtension) {
        statusText.textContent = t("invalidImage");

        event.target.value = "";

        selectedImageFile = null;

        return;
    }

    selectedImageFile = file;

    statusText.textContent = t("imageReady") + file.name;
}


// Upload image button
attachImageButton?.addEventListener("click", () => {
    if (chatImageInput) {
        chatImageInput.click();
    }
});


// Capture image button
captureImageButton?.addEventListener("click", () => {
    if (chatCameraInput) {
        chatCameraInput.click();
    }
});


// Listen for selected images
chatImageInput?.addEventListener(
    "change",
    handleSelectedChatImage
);

chatCameraInput?.addEventListener(
    "change",
    handleSelectedChatImage
);


// --------------------------------------------------
// Send message and analyze image
// --------------------------------------------------

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = userInput.value.trim();

    const imageToSend = selectedImageFile;

    if (!message && !imageToSend) return;

    sendButton.disabled = true;

    statusText.textContent = imageToSend
        ? t("analyzingImage")
        : t("thinking");

    let imagePreviewUrl = null;

    try {
        if (!conversationId) {
            await createConversation();
        }

        if (chatBox.querySelector(".welcome-screen")) {
            chatBox.innerHTML = "";
        }

        if (imageToSend) {
            imagePreviewUrl = URL.createObjectURL(imageToSend);
        }

        addMessage(
            "user",
            message || t("analyzeImagePrompt"),
            imagePreviewUrl
        );

        userInput.value = "";

        let response;

        const intent = detectNutritionIntent(message);
        const hadImage = Boolean(imageToSend);

        // ------------------------------------------
        // Image analysis
        // ------------------------------------------

        if (imageToSend) {
            const formData = new FormData();

            formData.append(
                "image",
                imageToSend,
                imageToSend.name || "captured-image.jpg"
            );

            formData.append(
                "mode",
                intent === "fridge"
                    ? "fridge_to_meal"
                    : intent === "label"
                        ? "label_scanner"
                        : "food_image_question"
            );

            formData.append("notes", message);
            formData.append("conversation_id", conversationId);
            formData.append("language", currentLanguage);

            response = await fetch("/api/tools/vision", {
                method: "POST",
                body: formData
            });
        }

        // ------------------------------------------
        // Food swaps and meal score
        // ------------------------------------------

        else if (intent === "food" || intent === "meal") {
            response = await fetch(
                intent === "food"
                    ? "/api/tools/food-swap"
                    : "/api/tools/meal-score",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        [intent === "food" ? "food" : "meal"]: message,
                        conversation_id: conversationId,
                        language: currentLanguage
                    })
                }
            );
        }

        // ------------------------------------------
        // Normal chat
        // ------------------------------------------

        else {
            const contextualMessage = intent === "fridge"
                ? (
                    currentLanguage === "en"
                        ? `Suggest practical meals using these available ingredients, considering my health profile: ${message}`
                        : `اقترح وجبات عملية باستخدام هذه المكونات المتوفرة مع مراعاة ملفي الصحي: ${message}`
                )
                : message;

            response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    conversation_id: conversationId,
                    message: contextualMessage,
                    language: currentLanguage
                })
            });
        }

        // ------------------------------------------
        // Handle server response
        // ------------------------------------------

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || t("requestFailed"));
        }

        addMessage(
            "assistant",
            data.response || t("done")
        );

        // Clear the selected image only after success
        if (hadImage && selectedImageFile === imageToSend) {
            selectedImageFile = null;

            if (chatImageInput) {
                chatImageInput.value = "";
            }

            if (chatCameraInput) {
                chatCameraInput.value = "";
            }
        }

        if (message && !hadImage) {
            await maybeConfirmProfileFact(message);
        }

        statusText.textContent = "";

        await refreshConversationsList();

    } catch (error) {
        statusText.textContent = t("errorPrefix") + error.message;

    } finally {
        if (imagePreviewUrl) {
            URL.revokeObjectURL(imagePreviewUrl);
        }

        sendButton.disabled = false;

        userInput.focus();
    }
});


// --------------------------------------------------
// Initialize
// --------------------------------------------------

initializeChat();


// --------------------------------------------------
// Chat tools shortcuts
// --------------------------------------------------

document
    .querySelectorAll(".chat-tools-popover [data-prompt-ar][data-prompt-en]")
    .forEach(button => {
        button.addEventListener("click", () => {
            const prompt = currentLanguage === "en"
                ? button.dataset.promptEn
                : button.dataset.promptAr;

            userInput.value = prompt || "";

            userInput.focus();

            const menu = button.closest("details");

            if (menu) {
                menu.open = false;
            }
        });
    });


// --------------------------------------------------
// Camera modal
// --------------------------------------------------

const cameraModal = document.getElementById("camera-modal");
const cameraPreview = document.getElementById("camera-preview");
const cameraCanvas = document.getElementById("camera-canvas");

const takePhotoButton = document.getElementById("take-photo-button");
const closeCameraButton = document.getElementById("close-camera-button");
const captureButton = document.getElementById("capture-image-button");

let cameraStream = null;


async function openCamera() {
    if (!navigator.mediaDevices?.getUserMedia) {
        alert(t("cameraUnsupported"));
        return;
    }

    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "user"
            },
            audio: false
        });

        cameraPreview.srcObject = cameraStream;
        cameraModal.hidden = false;

        await cameraPreview.play();

    } catch (error) {
        console.error("Camera error:", error);

        if (error.name === "NotAllowedError") {
            alert(t("cameraPermission"));

        } else if (error.name === "NotFoundError") {
            alert(t("cameraNotFound"));

        } else {
            alert(t("cameraError"));
        }

        closeCamera();
    }
}


function closeCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    if (cameraPreview) {
        cameraPreview.srcObject = null;
    }

    if (cameraModal) {
        cameraModal.hidden = true;
    }
}


captureButton?.addEventListener("click", openCamera);

closeCameraButton?.addEventListener("click", closeCamera);


takePhotoButton?.addEventListener("click", () => {
    if (!cameraStream || !cameraPreview.videoWidth) {
        alert(t("cameraNotReady"));
        return;
    }

    cameraCanvas.width = cameraPreview.videoWidth;
    cameraCanvas.height = cameraPreview.videoHeight;

    const context = cameraCanvas.getContext("2d");

    context.drawImage(
        cameraPreview,
        0,
        0,
        cameraCanvas.width,
        cameraCanvas.height
    );

    cameraCanvas.toBlob(blob => {
        if (!blob) {
            alert(t("captureError"));
            return;
        }

        selectedImageFile = new File(
            [blob],
            "qoot-camera-capture.jpg",
            { type: "image/jpeg" }
        );

        if (statusText) {
            statusText.textContent = t("photoCaptured");
        }

        closeCamera();

    }, "image/jpeg", 0.9);
});


cameraModal?.addEventListener("click", event => {
    if (event.target === cameraModal) {
        closeCamera();
    }
});