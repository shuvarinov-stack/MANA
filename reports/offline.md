# Установка MANA без сети

[Журнал GitHub Actions №2](https://github.com/shuvarinov-stack/MANA/actions/runs/50042896619/job/154269396971) · 17 декабря 2026

OpenWrt 24.10.7 x86-64, контейнер с отключенной сетью, 480 МБ ОЗУ. Установщик SHA-256 678dd6ed1758ffcdfc869d8cc87e097265686b7fd9d7b47cfa9c29b00940e893. Две установки с MANA_OFFLINE=1 завершены. Проверены наличие встроенных списков, страницы LuCI, файлы Web UI, адреса в zms и zmw и синтаксис модулей BusyBox ash.

В этом тесте нет обычной загрузки procd. Службы входа не ответили вовремя. В образе отсутствовали curl и unzip. Тест не подтверждает авторизацию, работу внешних сервисов и совместимость с железом. Первый запуск без MANA_OFFLINE превысил время ожидания.

```
2026-12-17T11:32:06.4459329Z DISTRIB_RELEASE='24.10.7'
2026-12-17T11:32:06.4464373Z Offline installation 1
2026-12-17T11:33:44.1513497Z Offline installation 2
2026-12-17T11:35:21.8626250Z MANA offline panel install and reinstall passed
```
