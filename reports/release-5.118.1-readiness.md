# MANA 5.118.1 — аудит готовности к релизу

Дата: 2026-12-17. Проверенный исходный commit: `3dc9009c59d25b0a57cdc48592902e90081a2f48`.

## Подтверждено

- [ARM64 CI](https://github.com/shuvarinov-stack/MANA/actions/runs/50056837518): OpenWrt 24.10.7 armsr/armv8, aarch64. Установка RC2 и обновление на 5.118.1 в контейнере без сети, сохранение контрольного файла состояния, отклонение поврежденного обновления, регистрация RPC, HTTP и app.js на loopback.
- [x86-64 CI](https://github.com/shuvarinov-stack/MANA/actions/runs/50056837339): аналогичная проверка обновления.
- tools/verify_mana.py проверяет пять основных скриптов на прямые ссылки StressOzz/Zapret-Manager и StressOzz/Test, синтаксис и встроенные блоки. Основной URL обновления указывает на shuvarinov-stack/MANA.
- NOTICE сохраняет авторство исходного проекта. Ссылки на него в документации и архивном workflow не являются runtime-зависимостями.

## Обнаруженные зависимости (статический аудит, не исчерпывающий SBOM)

| Компонент | Источники, обнаруженные в скриптах | Риск |
| --- | --- | --- |
| OpenWrt | downloads.openwrt.org, mirrors, packages.routerich.ru | пакеты, ABI, доступность |
| Zapret | alex0310/zapret2-openwrt, remittor/zapret-openwrt, bol-van/zapret2, Flowseal/zapret-discord-youtube | внешние версии и данные |
| Mihomo и интерфейс | MetaCubeX/mihomo, MetaCubeX/metacubexd | latest, бинарники |
| MagiTrickle | MagiTrickle/MagiTrickle | latest, пакеты |
| ByeDPI и NetShift | DPITrickster/ByeDPI-OpenWrt, yandexru45/netshift | latest, пакеты |
| sing-box / naiveproxy | yandexru45/sing-box-extended-lite, shtorm-7/sing-box-extended, klzgrad/naiveproxy | внешние пакеты |
| Telegram proxy / Steer | spatiumstas/tg-ws-proxy-go, valnesfjord/tg-ws-proxy-rs, GitLab xyzmean/brb, splify2/releases, splify2/steer | внешние пакеты и скрипты |
| AWG / Tailscale | 2Grey/awg-openwrt, Slava-Shchipunov/awg-openwrt, gunanovo/openwrt-tailscale, Tokisaki-Galaxy/luci-app-tailscale-community | ABI ядра, пакеты |
| Списки | hagezi/dns-blocklists, Dushnilin/tachyon-lists, itdoginfo/allow-domains, MetaCubeX/meta-rules-dat | изменения без фиксации версии |
| Редактор Ace | ajaxorg/ace, ajaxorg/ace-builds, cdnjs | CDN, версия |
| Сетевые сервисы | DNS, Cloudflare WARP, IP-сервисы | функциональная внешняя зависимость |

URL могут строиться из переменных; инвентаризация не доказывает отсутствие других зависимостей. Не заменять сторонние ссылки на несуществующие зеркала. Перед зеркалированием проверить лицензии каждого компонента.

## Условия стабильного релиза

- [x] ARM64 и x86-64: ограниченный тест установки и обновления 5.118.1 в контейнере.
- [ ] Инвентаризация всех загрузок, включая динамические URL, выбор версий, архитектур, лицензий и SHA-256.
- [ ] Подготовка локального набора обязательных пакетов, проверка целостности до выполнения и тест при отключении внешних источников. Сетевые функции не обещают работу без интернета.
- [ ] Проверка полного запуска procd, авторизации, перезагрузки, восстановления, сетевых модулей и совместимости с GL-MT3000 на отдельном стенде.
- [ ] Проверка обновления с фактической опубликованной версии, сценария отката и упаковки релизных файлов с SHA256SUMS.
- [ ] Публикация стабильного релиза только после прохождения условий выше.

Не обновлять main или действующий роутер: RC2 получает обновления из main. Стабильный тег пока не создан. Отдельные старые отчеты об offline и MT3000 относятся к RC2, а не к полноценной проверке 5.118.1.
