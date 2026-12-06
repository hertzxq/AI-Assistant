# AI Assistant

Демонстрационный AI-ассистент для поддержки SaaS-сервиса. Он ищет релевантные фрагменты в базе знаний и использует их, чтобы отвечать на вопросы о сервисе, например о сбросе пароля, смене почты и лимитах API.

- **База знаний.** Markdown-документы разбиваются на фрагменты, а их эмбеддинги хранятся в PostgreSQL с расширением pgvector.
- **Агент поддержки.** Ищет по базе знаний, показывает демонстрационные данные о подписке и платежах и может сохранить обращение в PostgreSQL. История диалога хранится в памяти процесса по `thread_id`.
- **Маршрутизация.** Сценарий на LangGraph направляет вопрос в базу знаний или в демонстрационный биллинг.

Проект использует FastAPI, LangChain, LangGraph, Google Gemini, SQLAlchemy и Alembic. Для трассировки в коде подключён Langfuse.

## Локальный запуск

Понадобятся Python 3.11 или новее, Docker с Compose и API-ключ Google Gemini. Команды запускаются из корня репозитория.

1. Создайте виртуальное окружение и установите зависимости.

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Создайте файл `.env` и подставьте свой ключ Gemini.

   ```dotenv
   CHAT_MODEL_API_KEY=your_gemini_api_key
   EMBEDDING_MODEL=google_genai:gemini-embedding-001
   DATABASE_URL=postgresql+psycopg://course:course@127.0.0.1:55432/ai_course
   ```

3. Запустите PostgreSQL. После того как база будет готова принимать подключения, включите pgvector и примените миграции.

   ```bash
   docker compose up -d db
   docker compose exec -T db psql -v ON_ERROR_STOP=1 -U course -d ai_course \
     -c 'CREATE EXTENSION IF NOT EXISTS vector;'
   alembic upgrade head
   ```

4. Перед индексацией проверьте размерность эмбеддингов. В текущей версии проекта `get_embeddings()` в `app/ai/embeddings.py` передаёт `dimensions`, а интеграция Google читает `output_dimensionality`. Для Gemini параметр должен быть `output_dimensionality=settings.embedding_dimensions`, чтобы размер вектора совпал с колонкой `vector(768)`.

   После настройки проиндексируйте документы и запустите API.

   ```bash
   python -m scripts.index_documents
   python -m uvicorn app.main:app --reload
   ```

   Индексатор добавляет фрагменты в таблицу `chunks`. Повторный запуск с теми же документами добавит дубликаты.

## API

Swagger UI доступен по адресу [localhost:8000/docs](http://127.0.0.1:8000/docs).

| Метод и путь | Что делает |
| --- | --- |
| `POST /ask` | Возвращает ответ, идентификаторы фрагментов и признак необходимости помощи сотрудника поддержки. |
| `POST /ask/stream` | Передаёт ответ частями через Server-Sent Events. |
| `POST /agent` | Запускает агента с инструментами поиска, биллинга и создания обращений. Принимает `question` и `thread_id`. |
| `POST /workflow` | Возвращает ответ и категорию запроса (`knowledge` или `billing`). |

```bash
curl http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Как сбросить пароль?"}'
```

## Структура репозитория

- `app/` — API, логика ассистента, сервисы и работа с базой данных.
- `data/docs/` — демонстрационная база знаний.
- `scripts/index_documents.py` — индексация Markdown-документов.
- `alembic/` — миграции PostgreSQL.
