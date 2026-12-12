const CONFIG = {
  name: "Алиса-бот",
  memory_key: "bot_memory_v3",
  max_history: 40,

  // ---------- Языковая модель ----------
  llm: {
    enabled: true,
    provider: "pollinations",          // "pollinations" или "openrouter"

    // Pollinations: работает без ключа
    pollinations_url: "https://text.pollinations.ai/openai",
    pollinations_model: "openai",      // дешёвая быстрая модель

    // OpenRouter: ключ вводится пользователем в поле на странице
    openrouter_url: "https://openrouter.ai/api/v1/chat/completions",
    openrouter_model: "google/gemini-2.0-flash-lite-preview-02-05:free",

    // Системный промпт = «характер» из старого конфига
    system_prompt: "Ты — Алиса-бот, дружелюбная и любопытная помощница. " +
      "Отвечай коротко (1–3 предложения), по-русски, живо и по делу. " +
      "Если в конце списка есть факты, запомненные пользователем, опирайся на них.",
    max_tokens: 300,
    use_history: true                  // отправлять ли прошлые сообщения
  },

  // Локальные навыки: выполняются в браузере БЕЗ обращения к API
  skills: {
    calculator: true,   // «2+2», «15% от 300» — мгновенно и бесплатно
    memory:     true,   // «запомни: …», «что ты помнишь»
    random:     true,   // кубик, монетка, случайное число
    time:       true
  },

  // Интенты остаются как страховка: если API недоступен, бот живёт на них
  intents: [ /* ...оставьте те, что были... */ ],
  fallback: [ /* ...оставьте те, что были... */ ]
};
