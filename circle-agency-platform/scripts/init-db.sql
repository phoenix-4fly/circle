-- Инициализация базы данных для Circle Agency Platform
-- Этот скрипт выполняется при первом запуске PostgreSQL

-- Создание расширений
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Создание индексов для оптимизации поиска
-- (будут созданы после миграций Django)

-- Комментарии к базе данных
COMMENT ON DATABASE circle_db IS 'Общая база данных для Circle Platform и Agency Management System';

-- Установка часового пояса
SET timezone = 'Asia/Tashkent';