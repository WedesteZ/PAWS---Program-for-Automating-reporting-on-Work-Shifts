# ER-диаграмма PAWS

Схема БД PostgreSQL. Источник: `src/orm_models.py` и миграция `migrations/versions/b7f0d4e4825f_initial_schema.py`.

```mermaid
erDiagram
    employees ||--o{ shifts : "работает в"
    employees ||--o| users : "имеет учётную запись"
    shifts ||--o{ completed_works : "содержит"
    users ||--o{ reports : "формирует"
    reports ||--o{ report_employees : "включает"
    employees ||--o{ report_employees : "попадает в отчёт"

    employees {
        uuid id PK
        varchar_150 full_name "NOT NULL, CHECK <> ''"
        varchar_50 position "NOT NULL"
        varchar_100 department
        date hire_date "DEFAULT current_date"
        varchar_20 phone
        varchar_100 email
        boolean is_active "DEFAULT true"
    }

    users {
        uuid id PK
        varchar_30 login UK "NOT NULL"
        varchar_128 password_hash "NOT NULL"
        varchar_20 user_role "admin, manager, employee"
        uuid employee_id FK, UK "RESTRICT"
    }

    shifts {
        uuid id PK
        uuid employee_id FK "RESTRICT"
        timestamp start_at "NOT NULL"
        timestamp end_at "CHECK end_at > start_at"
        varchar_20 status "draft, confirmed, closed"
        varchar_500 note
        timestamptz created_at "DEFAULT now()"
        timestamptz updated_at
    }

    completed_works {
        uuid id PK
        uuid shift_id FK "CASCADE"
        varchar_500 description "NOT NULL, CHECK <> ''"
        date work_date
        varchar_500 details
    }

    reports {
        uuid id PK
        varchar_20 report_type "daily, summary"
        date date_from "CHECK date_from <= date_to"
        date date_to
        varchar_10 file_format "pdf, xlsx"
        varchar_255 file_path
        timestamptz created_at "DEFAULT now()"
        uuid created_by FK "RESTRICT"
    }

    report_employees {
        uuid report_id PK, FK "CASCADE"
        uuid employee_id PK, FK "RESTRICT"
    }

    settings {
        varchar_50 setting_key PK
        varchar_255 setting_value "NOT NULL"
        varchar_255 description
        timestamptz created_at "DEFAULT now()"
        timestamptz updated_at
    }
```

## Правила целостности

- Каждая смена принадлежит одному сотруднику. Длительность не хранится, а считается как `end_at - start_at`.
- Ночная смена хранится с датой окончания следующего дня (`CHECK end_at > start_at`).
- При удалении смены удаляются её выполненные работы (`CASCADE`).
- Сотрудника и пользователя, на которых есть ссылки, удалить нельзя (`RESTRICT`); вместо удаления сотрудник деактивируется (`is_active`).
- Один сотрудник имеет не более одной учётной записи (`UNIQUE` на `users.employee_id`).
- Связь «многие ко многим» между `reports` и `employees` реализована через `report_employees`. Если строк для отчёта нет, он строится по всем сотрудникам.
- Таблица `settings` самостоятельная, связей с другими таблицами нет.
