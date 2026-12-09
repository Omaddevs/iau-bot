"""Bot matnlari: o'zbek, rus va ingliz tillarida."""

LANGS = ("uz", "ru", "en")
LANG_NAMES = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English"}

STATUSES = ("new", "reviewing", "in_progress", "resolved", "rejected")
CATEGORIES = ("study", "teacher", "dormitory", "finance", "library", "infrastructure", "canteen", "other")

T: dict[str, dict[str, str]] = {
    "choose_lang": {
        "uz": "🌐 Tilni tanlang / Выберите язык / Choose language",
        "ru": "🌐 Tilni tanlang / Выберите язык / Choose language",
        "en": "🌐 Tilni tanlang / Выберите язык / Choose language",
    },
    "welcome": {
        "uz": "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
              "<b>Rektorga murojaat botiga xush kelibsiz!</b>\n\n"
              "Ushbu bot orqali siz universitetimiz rektoriga o‘z murojaatlaringiz, takliflaringiz, "
              "shikoyatlaringiz va savollaringizni to‘g‘ridan-to‘g‘ri yuborishingiz mumkin.\n\n"
              "Har bir murojaat belgilangan tartibda ko‘rib chiqiladi va uning natijasi yuzasidan sizga xabar beriladi.\n\n"
              "Quyidagi menyudan kerakli bo‘limni tanlang 👇",
        "ru": "Здравствуйте, <b>{name}</b>! 👋\n\n"
              "<b>Добро пожаловать в бот обращений к ректору!</b>\n\n"
              "С помощью этого бота вы можете напрямую направить ректору нашего университета свои обращения, "
              "предложения, жалобы и вопросы.\n\n"
              "Каждое обращение рассматривается в установленном порядке, и о его результате вам будет сообщено.\n\n"
              "Выберите нужный раздел в меню ниже 👇",
        "en": "Hello, <b>{name}</b>! 👋\n\n"
              "<b>Welcome to the Rector's appeals bot!</b>\n\n"
              "With this bot you can send your appeals, suggestions, complaints and questions "
              "directly to the rector of our university.\n\n"
              "Every appeal is reviewed in the established order, and you will be informed of the outcome.\n\n"
              "Choose a section from the menu below 👇",
    },
    "main_menu": {"uz": "🏠 Asosiy menyu", "ru": "🏠 Главное меню", "en": "🏠 Main menu"},
    "use_menu": {
        "uz": "Iltimos, quyidagi menyudan foydalaning 👇",
        "ru": "Пожалуйста, воспользуйтесь меню ниже 👇",
        "en": "Please use the menu below 👇",
    },
    "lang_set": {"uz": "✅ Til o'zgartirildi.", "ru": "✅ Язык изменён.", "en": "✅ Language changed."},
    "info": {
        "uz": "ℹ️ <b>Bot haqida</b>\n\n"
              "Ushbu bot orqali <b>{univ}</b> talabalari, xodimlari va ota-onalar ma'muriyatga murojaat yuborishlari mumkin.\n\n"
              "<b>Murojaat bosqichlari:</b>\n"
              "🆕 <b>Qabul qilindi</b> — murojaat ro'yxatga olindi\n"
              "👀 <b>Ko'rib chiqilmoqda</b> — mas'ul xodim o'rganmoqda\n"
              "⚙️ <b>Jarayonda</b> — muammoni hal qilish choralari ko'rilmoqda\n"
              "✅ <b>Yakunlandi</b> — murojaat hal qilindi\n"
              "🚫 <b>Rad etildi</b> — murojaat asossiz deb topildi\n\n"
              "🕶 Anonim murojaatlarda shaxsingiz ma'muriyatga oshkor qilinmaydi.\n"
              "📌 Bir kunda {limit} tagacha murojaat yuborish mumkin.",
        "ru": "ℹ️ <b>О боте</b>\n\n"
              "Через этот бот студенты, сотрудники и родители <b>{univ}</b> могут направлять обращения администрации.\n\n"
              "<b>Этапы обращения:</b>\n"
              "🆕 <b>Принято</b> — обращение зарегистрировано\n"
              "👀 <b>На рассмотрении</b> — ответственный сотрудник изучает его\n"
              "⚙️ <b>В процессе</b> — принимаются меры по решению\n"
              "✅ <b>Завершено</b> — вопрос решён\n"
              "🚫 <b>Отклонено</b> — обращение признано необоснованным\n\n"
              "🕶 При анонимном обращении ваша личность не раскрывается администрации.\n"
              "📌 В день можно отправить не более {limit} обращений.",
        "en": "ℹ️ <b>About</b>\n\n"
              "Students, staff and parents of <b>{univ}</b> can use this bot to send appeals to the administration.\n\n"
              "<b>Appeal stages:</b>\n"
              "🆕 <b>Received</b> — the appeal has been registered\n"
              "👀 <b>Under review</b> — a responsible officer is studying it\n"
              "⚙️ <b>In progress</b> — action is being taken\n"
              "✅ <b>Resolved</b> — the issue has been resolved\n"
              "🚫 <b>Rejected</b> — the appeal was found groundless\n\n"
              "🕶 Anonymous appeals do not reveal your identity to the administration.\n"
              "📌 You can send up to {limit} appeals per day.",
    },

    # ---------- buttons
    "btn_complaint": {"uz": "📝 Shikoyat yuborish", "ru": "📝 Отправить жалобу", "en": "📝 Submit a complaint"},
    "btn_suggestion": {"uz": "💡 Taklif yuborish", "ru": "💡 Отправить предложение", "en": "💡 Submit a suggestion"},
    "btn_my": {"uz": "📋 Mening murojaatlarim", "ru": "📋 Мои обращения", "en": "📋 My appeals"},
    "btn_lang": {"uz": "🌐 Tilni o'zgartirish", "ru": "🌐 Сменить язык", "en": "🌐 Change language"},
    "btn_info": {"uz": "ℹ️ Bot haqida", "ru": "ℹ️ О боте", "en": "ℹ️ About"},
    "btn_cancel": {"uz": "❌ Bekor qilish", "ru": "❌ Отмена", "en": "❌ Cancel"},
    "btn_phone": {"uz": "📱 Raqamni yuborish", "ru": "📱 Отправить номер", "en": "📱 Share phone number"},
    "btn_anon_yes": {"uz": "🕶 Ha, anonim", "ru": "🕶 Да, анонимно", "en": "🕶 Yes, anonymously"},
    "btn_anon_no": {"uz": "👤 Yo'q, ismim bilan", "ru": "👤 Нет, от своего имени", "en": "👤 No, with my name"},
    "btn_send": {"uz": "✅ Yuborish", "ru": "✅ Отправить", "en": "✅ Send"},
    "btn_back": {"uz": "⬅️ Orqaga", "ru": "⬅️ Назад", "en": "⬅️ Back"},

    # ---------- appeal flow
    "start_complaint": {
        "uz": "📝 <b>Shikoyat yuborish</b>\n\nBir necha qadamda murojaatingizni rasmiylashtiramiz.",
        "ru": "📝 <b>Отправка жалобы</b>\n\nОформим ваше обращение за несколько шагов.",
        "en": "📝 <b>Submitting a complaint</b>\n\nWe will prepare your appeal in a few steps.",
    },
    "start_suggestion": {
        "uz": "💡 <b>Taklif yuborish</b>\n\nBir necha qadamda murojaatingizni rasmiylashtiramiz.",
        "ru": "💡 <b>Отправка предложения</b>\n\nОформим ваше обращение за несколько шагов.",
        "en": "💡 <b>Submitting a suggestion</b>\n\nWe will prepare your appeal in a few steps.",
    },
    "choose_category": {
        "uz": "🗂 <b>2-qadam.</b> Murojaatingiz qaysi yo'nalishga tegishli?",
        "ru": "🗂 <b>Шаг 2.</b> К какому направлению относится ваше обращение?",
        "en": "🗂 <b>Step 2.</b> Which area does your appeal relate to?",
    },
    "category_chosen": {"uz": "🗂 Kategoriya: <b>{cat}</b>", "ru": "🗂 Категория: <b>{cat}</b>", "en": "🗂 Category: <b>{cat}</b>"},
    "ask_anonymous": {
        "uz": "🔐 <b>1-qadam. Maxfiylik</b>\n\n"
              "Murojaatingizni qanday yubormoqchisiz?\n\n"
              "🕶 <b>Anonim</b> — ism-familiyangiz, telefoningiz, Telegram profilingiz va ID raqamingiz "
              "ma'muriyatga <b>ko'rsatilmaydi</b>. Ular hisobotlarga (Excel) ham tushmaydi.\n\n"
              "👤 <b>Ism bilan</b> — ma'lumotlaringizni faqat murojaatlar bilan ishlovchi mas'ul xodimlar ko'radi. "
              "Bu muammoni tezroq hal qilishga yordam beradi.\n\n"
              "🛡 <b>Bot xavfsizligi:</b>\n"
              "• Ma'muriyat sizga faqat shu bot orqali javob yozadi, shaxsiy chatingizga kira olmaydi\n"
              "• Ma'lumotlar faqat universitet serverida saqlanadi\n"
              "• Telegram ID raqamingiz faqat javobni sizga yetkazish uchun texnik tarzda saqlanadi\n\n"
              "<i>Tanlang 👇</i>",
        "ru": "🔐 <b>Шаг 1. Конфиденциальность</b>\n\n"
              "Как вы хотите отправить обращение?\n\n"
              "🕶 <b>Анонимно</b> — ваши ФИО, телефон, профиль Telegram и ID <b>не показываются</b> администрации "
              "и не попадают в отчёты (Excel).\n\n"
              "👤 <b>От своего имени</b> — ваши данные видят только ответственные сотрудники, работающие с обращениями. "
              "Это помогает быстрее решить вопрос.\n\n"
              "🛡 <b>Безопасность бота:</b>\n"
              "• Администрация отвечает вам только через этот бот и не получает доступа к вашим личным чатам\n"
              "• Данные хранятся только на сервере университета\n"
              "• Ваш Telegram ID хранится технически — только чтобы доставить вам ответ\n\n"
              "<i>Выберите 👇</i>",
        "en": "🔐 <b>Step 1. Privacy</b>\n\n"
              "How would you like to send your appeal?\n\n"
              "🕶 <b>Anonymously</b> — your name, phone, Telegram profile and ID are <b>not shown</b> to the administration "
              "and are not included in reports (Excel).\n\n"
              "👤 <b>With your name</b> — your details are seen only by the staff responsible for appeals. "
              "This helps resolve the issue faster.\n\n"
              "🛡 <b>Bot security:</b>\n"
              "• The administration replies only through this bot and has no access to your private chats\n"
              "• Data is stored only on the university's server\n"
              "• Your Telegram ID is stored technically, only to deliver the reply to you\n\n"
              "<i>Choose 👇</i>",
    },
    "anon_chosen_yes": {
        "uz": "🕶 <b>Anonim murojaat tanlandi.</b>\nShaxsingiz ma'muriyatga ko'rsatilmaydi, javob esa shu botga keladi. ✅",
        "ru": "🕶 <b>Выбрано анонимное обращение.</b>\nВаша личность не будет показана администрации, а ответ придёт в этот бот. ✅",
        "en": "🕶 <b>Anonymous appeal selected.</b>\nYour identity will not be shown to the administration; the reply will arrive in this bot. ✅",
    },
    "anon_chosen_no": {
        "uz": "👤 <b>Ism bilan murojaat tanlandi.</b>\nMa'lumotlaringizni faqat mas'ul xodimlar ko'radi. ✅",
        "ru": "👤 <b>Выбрано обращение от своего имени.</b>\nВаши данные увидят только ответственные сотрудники. ✅",
        "en": "👤 <b>Appeal with your name selected.</b>\nOnly the responsible staff will see your details. ✅",
    },
    "ask_name": {
        "uz": "👤 To'liq ism-familiyangizni kiriting:\n<i>Masalan: Aliyev Vali</i>",
        "ru": "👤 Введите ваши полные фамилию и имя:\n<i>Например: Алиев Вали</i>",
        "en": "👤 Enter your full name:\n<i>For example: Vali Aliyev</i>",
    },
    "bad_name": {
        "uz": "⚠️ Ism-familiya 3–100 ta belgidan iborat bo'lishi kerak. Qayta kiriting:",
        "ru": "⚠️ Имя должно содержать от 3 до 100 символов. Введите снова:",
        "en": "⚠️ The name must be 3–100 characters long. Please try again:",
    },
    "ask_phone": {
        "uz": "📱 Telefon raqamingizni yuboring — tugma orqali yoki <code>+998901234567</code> formatida yozing:",
        "ru": "📱 Отправьте номер телефона — кнопкой или в формате <code>+998901234567</code>:",
        "en": "📱 Share your phone number — with the button or in the format <code>+998901234567</code>:",
    },
    "bad_phone": {
        "uz": "⚠️ Telefon raqami noto'g'ri. Masalan: <code>+998901234567</code>",
        "ru": "⚠️ Неверный номер телефона. Например: <code>+998901234567</code>",
        "en": "⚠️ Invalid phone number. Example: <code>+998901234567</code>",
    },
    "ask_faculty": {
        "uz": "🎓 Fakultet, kurs va guruhingizni kiriting:\n<i>Masalan: Iqtisodiyot fakulteti, 2-kurs, 21-guruh</i>\n\n"
              "<i>Xodim yoki ota-ona bo'lsangiz — lavozim yoki «ota-ona» deb yozing.</i>",
        "ru": "🎓 Введите факультет, курс и группу:\n<i>Например: Экономический факультет, 2 курс, группа 21</i>\n\n"
              "<i>Если вы сотрудник или родитель — укажите должность или «родитель».</i>",
        "en": "🎓 Enter your faculty, year and group:\n<i>For example: Faculty of Economics, 2nd year, group 21</i>\n\n"
              "<i>If you are staff or a parent, write your position or “parent”.</i>",
    },
    "bad_faculty": {
        "uz": "⚠️ Iltimos, 2–150 ta belgi oralig'ida kiriting.",
        "ru": "⚠️ Пожалуйста, введите от 2 до 150 символов.",
        "en": "⚠️ Please enter 2–150 characters.",
    },
    "ask_text_complaint": {
        "uz": "📝 <b>Shikoyatingizni batafsil yozing.</b>\n\n"
              "<i>Muammoni aniq tasvirlang: nima, qachon va qayerda sodir bo'lgan. "
              "Rasm, video yoki hujjat ham biriktirishingiz mumkin — bunda matnni izoh (caption) sifatida yozing.</i>",
        "ru": "📝 <b>Подробно опишите вашу жалобу.</b>\n\n"
              "<i>Чётко опишите проблему: что, когда и где произошло. "
              "Можно приложить фото, видео или документ — тогда напишите текст в подписи (caption).</i>",
        "en": "📝 <b>Describe your complaint in detail.</b>\n\n"
              "<i>Explain clearly what happened, when and where. "
              "You may attach a photo, video or document — then put the text in its caption.</i>",
    },
    "ask_text_suggestion": {
        "uz": "💡 <b>Taklifingizni batafsil yozing.</b>\n\n"
              "<i>Nimani yaxshilash mumkinligi va qanday amalga oshirishni tasvirlang. "
              "Rasm, video yoki hujjat ham biriktirishingiz mumkin — bunda matnni izoh (caption) sifatida yozing.</i>",
        "ru": "💡 <b>Подробно опишите ваше предложение.</b>\n\n"
              "<i>Что можно улучшить и как это реализовать. "
              "Можно приложить фото, видео или документ — тогда напишите текст в подписи (caption).</i>",
        "en": "💡 <b>Describe your suggestion in detail.</b>\n\n"
              "<i>What could be improved and how. "
              "You may attach a photo, video or document — then put the text in its caption.</i>",
    },
    "text_too_short": {
        "uz": "⚠️ Matn juda qisqa. Iltimos, kamida {n} ta belgi yozing.",
        "ru": "⚠️ Слишком короткий текст. Напишите не менее {n} символов.",
        "en": "⚠️ The text is too short. Please write at least {n} characters.",
    },
    "text_too_long": {
        "uz": "⚠️ Matn juda uzun. Maksimal {n} ta belgi.",
        "ru": "⚠️ Слишком длинный текст. Максимум {n} символов.",
        "en": "⚠️ The text is too long. Maximum {n} characters.",
    },
    "media_no_caption": {
        "uz": "⚠️ Faylga izoh (caption) qo'shib qayta yuboring — murojaat matnini izohga yozing.",
        "ru": "⚠️ Отправьте файл повторно с подписью (caption) — напишите в ней текст обращения.",
        "en": "⚠️ Please resend the file with a caption containing your appeal text.",
    },
    "unsupported": {
        "uz": "⚠️ Bu turdagi xabar qabul qilinmaydi. Matn, rasm, video yoki hujjat yuboring.",
        "ru": "⚠️ Такой тип сообщения не поддерживается. Отправьте текст, фото, видео или документ.",
        "en": "⚠️ This message type is not supported. Send text, a photo, a video or a document.",
    },
    "preview": {
        "uz": "🔍 <b>Murojaatingizni tekshiring</b>\n\n"
              "📌 Turi: <b>{type}</b>\n🗂 Kategoriya: <b>{category}</b>\n👤 Yuboruvchi: <b>{sender}</b>\n📎 Fayl: {file}\n\n"
              "💬 <b>Matn:</b>\n<blockquote>{text}</blockquote>\n\nHammasi to'g'rimi?",
        "ru": "🔍 <b>Проверьте обращение</b>\n\n"
              "📌 Тип: <b>{type}</b>\n🗂 Категория: <b>{category}</b>\n👤 Отправитель: <b>{sender}</b>\n📎 Файл: {file}\n\n"
              "💬 <b>Текст:</b>\n<blockquote>{text}</blockquote>\n\nВсё верно?",
        "en": "🔍 <b>Check your appeal</b>\n\n"
              "📌 Type: <b>{type}</b>\n🗂 Category: <b>{category}</b>\n👤 Sender: <b>{sender}</b>\n📎 File: {file}\n\n"
              "💬 <b>Text:</b>\n<blockquote>{text}</blockquote>\n\nIs everything correct?",
    },
    "file_yes": {"uz": "✅ biriktirilgan", "ru": "✅ прикреплён", "en": "✅ attached"},
    "file_no": {"uz": "—", "ru": "—", "en": "—"},
    "submitted": {
        "uz": "✅ <b>Murojaatingiz qabul qilindi!</b>\n\n"
              "🆔 Murojaat raqami: <b>#{id}</b>\n📊 Holati: 🆕 Qabul qilindi\n\n"
              "Murojaatingiz ma'muriyatga yetkazildi. Holat o'zgarganda sizga xabar beramiz. "
              "Barcha murojaatlaringizni «📋 Mening murojaatlarim» bo'limida kuzatishingiz mumkin.",
        "ru": "✅ <b>Ваше обращение принято!</b>\n\n"
              "🆔 Номер обращения: <b>#{id}</b>\n📊 Статус: 🆕 Принято\n\n"
              "Обращение передано администрации. Мы сообщим вам об изменении статуса. "
              "Следить за обращениями можно в разделе «📋 Мои обращения».",
        "en": "✅ <b>Your appeal has been received!</b>\n\n"
              "🆔 Appeal number: <b>#{id}</b>\n📊 Status: 🆕 Received\n\n"
              "It has been delivered to the administration. We will notify you when the status changes. "
              "You can track your appeals in “📋 My appeals”.",
    },
    "cancelled": {"uz": "❌ Bekor qilindi.", "ru": "❌ Отменено.", "en": "❌ Cancelled."},
    "expired": {
        "uz": "⌛ Bu tugma eskirgan. Menyudan qayta boshlang.",
        "ru": "⌛ Кнопка устарела. Начните заново из меню.",
        "en": "⌛ This button has expired. Please start again from the menu.",
    },
    "limit_reached": {
        "uz": "⚠️ 24 soat ichida {n} tadan ortiq murojaat yuborib bo'lmaydi. Iltimos, keyinroq urinib ko'ring.",
        "ru": "⚠️ За 24 часа можно отправить не более {n} обращений. Пожалуйста, попробуйте позже.",
        "en": "⚠️ You cannot send more than {n} appeals within 24 hours. Please try again later.",
    },

    # ---------- my appeals
    "my_empty": {
        "uz": "📭 Sizda hali murojaatlar yo'q.",
        "ru": "📭 У вас пока нет обращений.",
        "en": "📭 You have no appeals yet.",
    },
    "my_list": {
        "uz": "📋 <b>Sizning murojaatlaringiz</b> (oxirgi {n} ta)\n\nBatafsil ko'rish uchun tanlang 👇",
        "ru": "📋 <b>Ваши обращения</b> (последние {n})\n\nВыберите для подробностей 👇",
        "en": "📋 <b>Your appeals</b> (last {n})\n\nSelect one for details 👇",
    },
    "my_detail": {
        "uz": "🆔 <b>Murojaat #{id}</b>\n\n📌 Turi: {type}\n🗂 Kategoriya: {category}\n📊 Holati: <b>{status}</b>\n"
              "🕒 Yuborilgan: {date}{rating}\n\n💬 <b>Matn:</b>\n<blockquote expandable>{text}</blockquote>{replies}",
        "ru": "🆔 <b>Обращение #{id}</b>\n\n📌 Тип: {type}\n🗂 Категория: {category}\n📊 Статус: <b>{status}</b>\n"
              "🕒 Отправлено: {date}{rating}\n\n💬 <b>Текст:</b>\n<blockquote expandable>{text}</blockquote>{replies}",
        "en": "🆔 <b>Appeal #{id}</b>\n\n📌 Type: {type}\n🗂 Category: {category}\n📊 Status: <b>{status}</b>\n"
              "🕒 Sent: {date}{rating}\n\n💬 <b>Text:</b>\n<blockquote expandable>{text}</blockquote>{replies}",
    },
    "your_rating": {"uz": "\n⭐ Bahoyingiz: {r}/5", "ru": "\n⭐ Ваша оценка: {r}/5", "en": "\n⭐ Your rating: {r}/5"},
    "replies_header": {
        "uz": "\n\n📩 <b>Ma'muriyat javoblari:</b>",
        "ru": "\n\n📩 <b>Ответы администрации:</b>",
        "en": "\n\n📩 <b>Administration replies:</b>",
    },

    # ---------- notifications to user
    "status_changed": {
        "uz": "🔔 <b>Murojaatingiz holati yangilandi</b>\n\n🆔 Murojaat: <b>#{id}</b>\n📊 Yangi holat: <b>{status}</b>\n\n{hint}",
        "ru": "🔔 <b>Статус вашего обращения обновлён</b>\n\n🆔 Обращение: <b>#{id}</b>\n📊 Новый статус: <b>{status}</b>\n\n{hint}",
        "en": "🔔 <b>Your appeal status has been updated</b>\n\n🆔 Appeal: <b>#{id}</b>\n📊 New status: <b>{status}</b>\n\n{hint}",
    },
    "hint_new": {"uz": "", "ru": "", "en": ""},
    "hint_reviewing": {
        "uz": "👀 Mas'ul xodim murojaatingizni o'rganmoqda.",
        "ru": "👀 Ответственный сотрудник изучает ваше обращение.",
        "en": "👀 A responsible officer is studying your appeal.",
    },
    "hint_in_progress": {
        "uz": "⚙️ Murojaatingiz bo'yicha amaliy choralar ko'rilmoqda.",
        "ru": "⚙️ По вашему обращению принимаются меры.",
        "en": "⚙️ Action is being taken on your appeal.",
    },
    "hint_resolved": {
        "uz": "✅ Murojaatingiz hal qilindi. Murojaat uchun rahmat!",
        "ru": "✅ Ваше обращение решено. Спасибо за обращение!",
        "en": "✅ Your appeal has been resolved. Thank you for reaching out!",
    },
    "hint_rejected": {
        "uz": "🚫 Afsuski, murojaatingiz rad etildi. Batafsil ma'lumot uchun ma'muriyat javobini kuting.",
        "ru": "🚫 К сожалению, обращение отклонено. Подробности — в ответе администрации.",
        "en": "🚫 Unfortunately, your appeal was rejected. See the administration's reply for details.",
    },
    "admin_reply": {
        "uz": "📩 <b>Murojaatingizga javob keldi</b>\n\n🆔 Murojaat: <b>#{id}</b>\n━━━━━━━━━━━━━━━━━━\n{text}\n"
              "━━━━━━━━━━━━━━━━━━\n<i>Hurmat bilan, {univ} ma'muriyati</i>",
        "ru": "📩 <b>Получен ответ на ваше обращение</b>\n\n🆔 Обращение: <b>#{id}</b>\n━━━━━━━━━━━━━━━━━━\n{text}\n"
              "━━━━━━━━━━━━━━━━━━\n<i>С уважением, администрация {univ}</i>",
        "en": "📩 <b>You have received a reply to your appeal</b>\n\n🆔 Appeal: <b>#{id}</b>\n━━━━━━━━━━━━━━━━━━\n{text}\n"
              "━━━━━━━━━━━━━━━━━━\n<i>Kind regards, {univ} administration</i>",
    },
    "ask_rating": {
        "uz": "⭐ Murojaatingiz bo'yicha ko'rsatilgan xizmatni baholang:",
        "ru": "⭐ Оцените, пожалуйста, качество работы по вашему обращению:",
        "en": "⭐ Please rate how your appeal was handled:",
    },
    "rated": {"uz": "🙏 Bahoyingiz uchun rahmat!", "ru": "🙏 Спасибо за оценку!", "en": "🙏 Thank you for your rating!"},
    "already_rated": {"uz": "Siz allaqachon baho bergansiz.", "ru": "Вы уже поставили оценку.", "en": "You have already rated."},

    # ---------- labels
    "type_complaint": {"uz": "📝 Shikoyat", "ru": "📝 Жалоба", "en": "📝 Complaint"},
    "type_suggestion": {"uz": "💡 Taklif", "ru": "💡 Предложение", "en": "💡 Suggestion"},
    "anonymous": {"uz": "🕶 Anonim", "ru": "🕶 Анонимно", "en": "🕶 Anonymous"},

    "st_new": {"uz": "🆕 Qabul qilindi", "ru": "🆕 Принято", "en": "🆕 Received"},
    "st_reviewing": {"uz": "👀 Ko'rib chiqilmoqda", "ru": "👀 На рассмотрении", "en": "👀 Under review"},
    "st_in_progress": {"uz": "⚙️ Jarayonda", "ru": "⚙️ В процессе", "en": "⚙️ In progress"},
    "st_resolved": {"uz": "✅ Yakunlandi", "ru": "✅ Завершено", "en": "✅ Resolved"},
    "st_rejected": {"uz": "🚫 Rad etildi", "ru": "🚫 Отклонено", "en": "🚫 Rejected"},

    "cat_study": {"uz": "📚 O'quv jarayoni", "ru": "📚 Учебный процесс", "en": "📚 Academic process"},
    "cat_teacher": {"uz": "👨‍🏫 O'qituvchilar", "ru": "👨‍🏫 Преподаватели", "en": "👨‍🏫 Teachers"},
    "cat_dormitory": {"uz": "🏠 Yotoqxona (TTJ)", "ru": "🏠 Общежитие", "en": "🏠 Dormitory"},
    "cat_finance": {"uz": "💳 Kontrakt va moliya", "ru": "💳 Контракт и финансы", "en": "💳 Tuition & finance"},
    "cat_library": {"uz": "📖 Kutubxona", "ru": "📖 Библиотека", "en": "📖 Library"},
    "cat_infrastructure": {"uz": "🏛 Bino va jihozlar", "ru": "🏛 Здания и оснащение", "en": "🏛 Buildings & facilities"},
    "cat_canteen": {"uz": "🍽 Oshxona", "ru": "🍽 Столовая", "en": "🍽 Canteen"},
    "cat_other": {"uz": "📎 Boshqa", "ru": "📎 Другое", "en": "📎 Other"},
}


def t(lang: str | None, key: str, **kwargs) -> str:
    lang = lang if lang in LANGS else "uz"
    text = T[key][lang]
    return text.format(**kwargs) if kwargs else text


def variants(key: str) -> set[str]:
    """Tugma matnining barcha tillardagi variantlari (filtrlar uchun)."""
    return {T[key][lang] for lang in LANGS}
