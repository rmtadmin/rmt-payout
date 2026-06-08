# RMT Payout — Кабинет исполнителя + крипто-выплаты

> Telegram Mini App для RMT-исполнителей. Еженедельные выплаты USDT на TON.

## Стек

- **Backend:** FastAPI + SQLAlchemy + SQLite
- **Bot:** aiogram 3
- **Frontend:** Vanilla JS + Telegram WebApp SDK
- **Payments:** External payment provider (configurable)
- **Deploy:** Docker Compose

## Структура

```
rmt_payout/
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── auth.py                 # Telegram initData validation
│   ├── models.py               # SQLAlchemy models
│   ├── db.py                   # Engine, session
│   ├── config.py               # Settings from .env
│   ├── routers/
│   │   ├── workers.py          # /api/me, /api/stats
│   │   ├── payouts.py          # /api/payouts
│   │   └── wallet.py           # /api/wallet
│   └── services/
│       └── ton_payout.py       # Payment provider client
├── bot/
│   ├── main.py                 # aiogram bot
│   └── handlers.py             # /start, notifications
├── frontend/
│   ├── index.html              # Mini App SPA
│   ├── app.js                  # Main logic
│   ├── style.css               # Telegram-native styling
│   └── tonconnect-manifest.json
├── scripts/
│   ├── weekly_payout.py        # Cron: collect pending, send to provider
│   └── gen_wallet.py           # One-time: generate TON wallet
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Модели

- **Worker** — tg_id, username, wallet_address, rating, joined_at
- **Task** — worker_id, amount_usd, description, completed_at
- **Payout** — worker_id, amount_usd, tx_hash, status, created_at

## API

| Endpoint | Method | Описание |
|----------|--------|----------|
| /api/me | GET | Профиль воркера |
| /api/stats | GET | Статистика (заработок, заказы) |
| /api/payouts | GET | История выплат |
| /api/wallet | GET | Текущий кошелёк |
| /api/wallet/connect | POST | Сохранить адрес кошелька |
| /health | GET | Health check |

## Payout flow

1. Менеджер начисляет суммы через tasks
2. `scripts/weekly_payout.py` — cron пятница вечер
3. Скрипт собирает pending → отправляет в payment provider
4. Provider обрабатывает транзакции, возвращает tx_hash
5. Бот уведомляет каждого воркера
6. Воркер видит в Mini App выплату + ссылку на tonviewer

## Deploy

```bash
cd ~/rmt_payout
cp .env.example .env  # fill in values
docker compose up -d
```

## Configuration

Payment provider is configured via environment variables:
- `PAYMENT_PROVIDER_URL` — provider API endpoint
- `PAYMENT_PROVIDER_KEY` — API authentication key

The system is provider-agnostic and can work with any service
that implements the batch payout API.

## Contributing

Security issues? Open an issue or contact directly.
PRs welcome for frontend, API, and general improvements.
