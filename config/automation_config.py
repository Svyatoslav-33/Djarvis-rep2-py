# Настройки автоматизации
AUTOMATION_ENABLED = True

# Расписание задач
SCHEDULE = {
    "daily_backup": {
        "time": "02:00",
        "enabled": True
    },
    "weekly_report": {
        "time": "03:00",
        "enabled": True
    }
}

# Настройки уведомлений
NOTIFICATIONS = {
    "email": {
        "enabled": False,
        "recipient": "user@example.com"
    },
    "telegram": {
        "enabled": True,
        "chat_id": "YOUR_CHAT_ID"
    }
}