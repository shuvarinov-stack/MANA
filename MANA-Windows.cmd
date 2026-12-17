@echo off
setlocal
chcp 65001 >nul
title MANA 5.118 RC2
echo MANA 5.118 RC2 - OpenWrt 192.168.10.1
echo Установщик меняет настройки роутера. Сначала сохраните резервную копию.
where ssh.exe >nul 2>&1 || (echo Требуется клиент OpenSSH Windows. & pause & exit /b 1)
choice /C YN /N /M "Установить MANA на 192.168.10.1? [Y/N] "
if errorlevel 2 exit /b 1
if not errorlevel 1 exit /b 1
ssh.exe -t root@192.168.10.1 "set -e; f=$(mktemp /tmp/mana.XXXXXX); trap 'rm -f $f' EXIT; wget -O $f https://raw.githubusercontent.com/shuvarinov-stack/MANA/7a521792e6fcd1ffeb16bdbcad25ce2f2d2810dc/ZapretManager_LuCI.sh; echo '678dd6ed1758ffcdfc869d8cc87e097265686b7fd9d7b47cfa9c29b00940e893  '$f | sha256sum -c -; sh -n $f; sh $f"
if errorlevel 1 (echo Ошибка установки или SSH. & pause & exit /b 1)
echo MANA - http://192.168.10.1:7788
pause
