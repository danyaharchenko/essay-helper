const translations = {
    ru: {
        pageTitle: "ЭссеМастер — Помощник по написанию сочинений",
        appName: "ЭссеМастер",
        offlineBadge: "Офлайн версия",
        defaultBadge: "Без ключей API и подписок",
        userPrefix: "Пользователь: ",
        accountBtn: "👤 Аккаунт",
        
        // Секция 1
        sec1Title: "1. Исходный текст и запрос",
        presetLabel: "Выберите готовый пресет текста:",
        presetNone: "-- Без пресета (только запрос и ссылки) --",
        presetTolstoy: "Л.Н. Толстой — О сострадании и истинной красоте",
        presetPaustovsky: "К.Г. Паустовский — О силе родного языка",
        presetCustom: "Свой собственный текст...",
        customTextLabel: "Свой текст (опционально):",
        customTextPlaceholder: "Вставьте текст или оставьте пустым, если используете ссылки...",
        promptLabel: "Запрос для ИИ (тема, проблема или задание):",
        promptPlaceholder: "Например: Выдели аргументы о роли доброты в жизни человека...",
        urlsLabel: "Ссылки на тексты (ИИ прочитает их):",
        addUrlBtn: "+ Добавить ссылку",
        urlsHint: "ИИ автоматически загрузит текст страниц по ссылкам и учтет их при анализе.",
        analyzeBtn: "🤖 Запустить анализ через Gemini",
        analyzingTitle: "ИИ анализирует текст, внешние ссылки и формирует аргументы...",
        analyzingSubtitle: "Подождите несколько секунд",

        // Секция 2
        sec2Title: "2. Анализ и аргументация",
        sec2Empty: "Нажмите «Найти триггеры», чтобы извлечь смысловые блоки и построить аргумент.",
        reqLabel: "🎯 Запрос: ",
        localMode: "Локальный режим",
        aiErrorPrefix: "Ошибка ИИ (API): ",
        illustrationsNotFound: "⚠️ Не удалось сформировать иллюстрации по теме. Попробуйте уточнить формулировку запроса или текст.",
        illustrationTitle: "📌 Пример-иллюстрация №",
        contextConsidered: "Контекст учтен",
        contextSnippet: "Отрезок контекста:",
        quoteFormatLabel: "Формат цитирования:",
        quoteDirectPrefix: "Прямая речь: ",
        quoteIndirectPrefix: "Косвенная речь: ",
        quotePartialPrefix: "Частичное цитирование: ",
        interpLabel: "Шаблон пояснения (микровывод):",
        btnInsertFull: "➕ Вставить аргумент целиком",
        btnInsertQuote: "💬 Только цитату",
        btnInsertInterp: "💡 Только пояснение",
        linkTitle: "🔗 Смысловая связь между иллюстрациями:",
        btnAddLink: "➕ Добавить связку в сочинение",

        // Секция 3
        sec3Title: "3. Черновик сочинения",
        btnSavedModal: "📂 Вставить сохраненный",
        savedStatus: "Сохранено",
        draftPlaceholder: "Сюда можно добавлять разобранные примеры в один клик или писать сочинение с нуля...",
        wordsLabel: "Слов: ",
        charsLabel: "Знаков: ",
        btnSaveManual: "💾 Сохранить",
        btnCopy: "📋 Копировать текст",

        // Модальное окно
        modalTitle: "📂 Восстановление черновика",
        modalTabManual: "💾 Мои сохранения (без лимита)",
        modalTabAuto: "⏱️ Автосохранения (до 5 шт.)",
        modalSubManual: "Выберите версию из ваших ручных сохранений (без ограничений по количеству):",
        modalSubAuto: "Выберите версию из истории автосохранений (хранятся последние 5):",
        modalLoading: "Загрузка текстов...",
        modalNotAuth: "Вы не авторизованы. <a href=\"auth.html\" class=\"text-indigo-600 hover:underline\">Войдите</a>, чтобы просматривать сохраненные тексты.",
        modalEmptyManual: "У вас пока нет ручных сохранений.<br>Используйте кнопку <b>«💾 Сохранить»</b> рядом с черновиком.",
        modalEmptyAuto: "История автосохранений пуста.<br>Начните писать текст в черновике — он автосохраняется каждую минуту.",
        modalLoadError: "Не удалось загрузить тексты с сервера.",
        btnInsertDraft: "Вставить ➔",
        btnClose: "Закрыть",

        // Оповещения и диалоги
        alertFillFields: "Пожалуйста, введите запрос для ИИ, выберите пресет или добавьте ссылку на текст!",
        alertFileProtocol: "Внимание: страница открыта как локальный файл (file:///).\nДля работы отправки запросов откройте страницу через сервер: http://localhost:8000/index.html",
        alertCopied: "Черновик скопирован в буфер обмена!",
        alertLoginToSave: "Для сохранения текстов войдите в аккаунт!",
        alertDraftEmpty: "Черновик пуст. Напишите что-нибудь перед сохранением.",
        promptSaveTitle: "Введите название для сохранения (или оставьте пустым):",
        alertSavedSuccess: "Текст успешно сохранен в вашу личную коллекцию!",
        alertServerFail: "Не удалось связаться с сервером.",
        fallbackServerNotice: "Убедитесь, что сервер запущен командой <code class=\"bg-slate-100 px-1 py-0.5 rounded\">python3 backend/server.py</code> и страница открыта по адресу <a href=\"http://localhost:8000\" class=\"text-indigo-600 underline\">http://localhost:8000</a>.",
        btnShowFallback: "Показать локальный разбор без сервера",

        // Auth страница
        authPageTitle: "Вход и Регистрация — ЭссеМастер",
        loginTab: "Вход",
        registerTab: "Регистрация",
        loginTitle: "Вход в аккаунт",
        loginSubtitle: "Добро пожаловать обратно в ЭссеМастер",
        registerTitle: "Создание аккаунта",
        registerSubtitle: "Зарегистрируйтесь для сохранения черновиков",
        nameLabel: "Имя пользователя",
        namePlaceholder: "Иван Иванов",
        emailLabel: "Электронная почта",
        passwordLabel: "Пароль",
        forgotPassword: "Забыли пароль?",
        rememberMe: "Запомнить меня на этом устройстве",
        termsAgree: "Я принимаю условия использования",
        btnSubmitLogin: "Войти",
        btnSubmitRegister: "Зарегистрироваться",
        authProcessing: "Обработка запроса...",
        authSuccessLogin: "Вход выполнен! Переход...",
        authSuccessRegister: "Регистрация успешна! Переход...",
        authDbNote: "🔒 Все учетные записи безопасно сохраняются в локальной базе данных SQLite.",
        authServerError: "Не удалось связаться с сервером. Убедитесь, что сервер backend/server.py запущен.",

        // Футер
        footerText: "ЭссеМастер &copy; 2026 — Автономный помощник анализа текста"
    },
    en: {
        pageTitle: "EssayMaster — Essay Writing Assistant",
        appName: "EssayMaster",
        offlineBadge: "Offline version",
        defaultBadge: "No API keys or subscriptions needed",
        userPrefix: "User: ",
        accountBtn: "👤 Account",

        // Section 1
        sec1Title: "1. Source Text & Prompt",
        presetLabel: "Choose a ready-made text preset:",
        presetNone: "-- No preset (prompt and URLs only) --",
        presetTolstoy: "L. Tolstoy — On Compassion and True Beauty",
        presetPaustovsky: "K. Paustovsky — On the Power of Native Language",
        presetCustom: "Custom text...",
        customTextLabel: "Custom text (optional):",
        customTextPlaceholder: "Paste text or leave empty if using URLs...",
        promptLabel: "Prompt for AI (topic, problem, or assignment):",
        promptPlaceholder: "For example: Highlight arguments about kindness in human life...",
        urlsLabel: "Source text links (AI will read them):",
        addUrlBtn: "+ Add Link",
        urlsHint: "AI will automatically fetch web pages from links and include them in analysis.",
        analyzeBtn: "🤖 Run Analysis via Gemini",
        analyzingTitle: "AI is analyzing text, external links, and forming arguments...",
        analyzingSubtitle: "Please wait a few seconds",

        // Section 2
        sec2Title: "2. Analysis & Arguments",
        sec2Empty: "Click «Run Analysis» to extract key semantic blocks and build arguments.",
        reqLabel: "🎯 Prompt: ",
        localMode: "Local mode",
        aiErrorPrefix: "AI Error (API): ",
        illustrationsNotFound: "⚠️ Could not generate illustrations for this topic. Try refining your prompt or text.",
        illustrationTitle: "📌 Evidence Example #",
        contextConsidered: "Context considered",
        contextSnippet: "Context snippet:",
        quoteFormatLabel: "Citation format:",
        quoteDirectPrefix: "Direct quote: ",
        quoteIndirectPrefix: "Indirect speech: ",
        quotePartialPrefix: "Partial quote: ",
        interpLabel: "Explanation template (micro-conclusion):",
        btnInsertFull: "➕ Insert full argument",
        btnInsertQuote: "💬 Quote only",
        btnInsertInterp: "💡 Explanation only",
        linkTitle: "🔗 Logical link between illustrations:",
        btnAddLink: "➕ Add link to draft",

        // Section 3
        sec3Title: "3. Essay Draft",
        btnSavedModal: "📂 Load Saved",
        savedStatus: "Saved",
        draftPlaceholder: "Insert structured examples here in one click or write your essay from scratch...",
        wordsLabel: "Words: ",
        charsLabel: "Characters: ",
        btnSaveManual: "💾 Save",
        btnCopy: "📋 Copy text",

        // Modal
        modalTitle: "📂 Restore Draft",
        modalTabManual: "💾 My Saves (unlimited)",
        modalTabAuto: "⏱️ Auto-saves (up to 5)",
        modalSubManual: "Choose a draft version from your manual saves (unlimited count):",
        modalSubAuto: "Choose a draft version from auto-save history (last 5 kept):",
        modalLoading: "Loading texts...",
        modalNotAuth: "You are not logged in. <a href=\"auth.html\" class=\"text-indigo-600 hover:underline\">Log in</a> to view saved drafts.",
        modalEmptyManual: "You have no manual saves yet.<br>Use the <b>«💾 Save»</b> button next to the draft.",
        modalEmptyAuto: "Auto-save history is empty.<br>Start typing in the draft — it auto-saves every minute.",
        modalLoadError: "Failed to load drafts from server.",
        btnInsertDraft: "Insert ➔",
        btnClose: "Close",

        // Alerts & Prompts
        alertFillFields: "Please enter an AI prompt, select a preset, or add a link to text!",
        alertFileProtocol: "Warning: page opened via file protocol (file:///).\nTo send requests, open via server: http://localhost:8000/index.html",
        alertCopied: "Draft copied to clipboard!",
        alertLoginToSave: "Please log in to save your essays!",
        alertDraftEmpty: "Draft is empty. Write something before saving.",
        promptSaveTitle: "Enter a title for this save (or leave empty):",
        alertSavedSuccess: "Text saved to your personal collection!",
        alertServerFail: "Failed to connect to server.",
        fallbackServerNotice: "Make sure the server is running with <code class=\"bg-slate-100 px-1 py-0.5 rounded\">python3 backend/server.py</code> and page is open at <a href=\"http://localhost:8000\" class=\"text-indigo-600 underline\">http://localhost:8000</a>.",
        btnShowFallback: "Show local analysis without server",

        // Auth page
        authPageTitle: "Sign In & Sign Up — EssayMaster",
        loginTab: "Sign In",
        registerTab: "Sign Up",
        loginTitle: "Sign in to account",
        loginSubtitle: "Welcome back to EssayMaster",
        registerTitle: "Create account",
        registerSubtitle: "Register to save your drafts and essays",
        nameLabel: "User Name",
        namePlaceholder: "John Doe",
        emailLabel: "Email address",
        passwordLabel: "Password",
        forgotPassword: "Forgot password?",
        rememberMe: "Remember me on this device",
        termsAgree: "I accept the terms of service",
        btnSubmitLogin: "Sign In",
        btnSubmitRegister: "Sign Up",
        authProcessing: "Processing request...",
        authSuccessLogin: "Signed in! Redirecting...",
        authSuccessRegister: "Registered successfully! Redirecting...",
        authDbNote: "🔒 All accounts are safely stored in local SQLite database.",
        authServerError: "Failed to connect to backend. Please ensure backend/server.py is running.",

        // Footer
        footerText: "EssayMaster &copy; 2026 — Offline Text Analysis Assistant"
    }
};

function getCurrentLang() {
    return localStorage.getItem('essayMasterLang') || 'ru';
}

function setLanguage(lang) {
    if (!translations[lang]) return;
    localStorage.setItem('essayMasterLang', lang);
    applyLanguage(lang);
}

function t(key) {
    const lang = getCurrentLang();
    return (translations[lang] && translations[lang][key]) || (translations['ru'] && translations['ru'][key]) || key;
}

function applyLanguage(lang) {
    const texts = translations[lang] || translations.ru;
    document.documentElement.lang = lang;

    // Обновляем селектор языка, если он есть
    const langSelect = document.getElementById('langSelect');
    if (langSelect && langSelect.value !== lang) {
        langSelect.value = lang;
    }

    // Текстовые элементы по data-i18n
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (texts[key]) {
            el.innerHTML = texts[key];
        }
    });

    // Плейсхолдеры по data-i18n-placeholder
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        if (texts[key]) {
            el.placeholder = texts[key];
        }
    });

    // Title документа
    if (texts.pageTitle && document.querySelector('title[data-i18n]')) {
        document.title = texts.pageTitle;
    }

    // Пользовательский бэйдж
    const userBadge = document.getElementById('userBadge');
    const savedUser = localStorage.getItem('essayMasterUser');
    if (userBadge) {
        if (savedUser) {
            userBadge.textContent = `${texts.userPrefix}${savedUser}`;
        } else {
            userBadge.textContent = texts.defaultBadge;
        }
    }

    // Перерисовка счетчиков слов, если на странице index
    if (typeof updateCounters === 'function') {
        updateCounters();
    }

    // Если есть открытые модалки или состояние формы на странице auth
    if (typeof updateAuthFormTexts === 'function') {
        updateAuthFormTexts();
    }
}
