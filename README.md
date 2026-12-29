# UI Автотесты PrestaShop (Pytest + Selenium + Selenoid + Docker)

## Подготовка хоста 
Добавьте локальный домен в `/etc/hosts`, чтобы магазин открывался с хоста по тому же адресу, что и в тестах:
```bash
echo "127.0.0.1 prestashop" | sudo tee -a /etc/hosts
```

## Запуск полного цикла

```bash
# Собрать образ с тестами
docker compose --profile tests build

# Поднять магазин, Selenoid и запустить тесты
docker compose --profile shop --profile selenoid --profile tests run --rm tests
```

## Раздельный старт

```bash
# Запустить только магазин или только Selenoid
docker compose --profile shop up -d
docker compose --profile selenoid up -d

# Остановить всё 
docker compose --profile shop --profile selenoid down -v
```

**сервисы:**
* Selenoid UI: `http://localhost/`
* PrestaShop: `http://prestashop:8081`
* Админ-панель: `http://prestashop:8081/administration` (`admin@example.com` / `Admin123!`)
* phpMyAdmin: `http://localhost:8888` (`root` / `admin`)

## Варианты запуска тестов

```bash
# В Docker через Selenoid (Chrome по умолчанию)
docker compose --profile tests run --rm tests

# В Docker на Firefox или запуск конкретного файла
docker compose --profile tests run --rm tests tests/test_currency.py --browser=firefox --url=http://prestashop:8081

# С хост-машины в Selenoid
pytest --browser=chrome --url=http://prestashop:8081 --selenoid=http://localhost/wd/hub

# Локально в установленных браузерах хоста
pytest --browser=firefox --url=http://prestashop:8081 --selenoid=local
```