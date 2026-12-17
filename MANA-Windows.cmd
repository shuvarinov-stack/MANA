@echo off
setlocal
chcp 65001 >nul
title MANA 5.118 RC1
echo MANA 5.118 RC1 - OpenWrt 192.168.10.1
echo Установщик меняет настройки роутера. Сначала сохраните резервную копию.
where ssh.exe >nul 2>&1 || (echo Требуется клиент OpenSSH Windows. & pause & exit /b 1)
choice /C YN /N /M "Установить MANA на 192.168.10.1? [Y/N] "
if errorlevel 2 exit /b 1
if not errorlevel 1 exit /b 1
ssh.exe -t root@192.168.10.1 "set -e; f=$(mktemp /tmp/mana.XXXXXX); trap 'rm -f $f' EXIT; wget -O $f https://raw.githubusercontent.com/shuvarinov-stack/MANA/223f830e11b30fc5f8daad37cba01088a745ab43/ZapretManager_LuCI.sh; echo '122edfa602ec9edea5e03f5d33261bb443aef052636e937e947a87f7f184c3ca  '$f | sha256sum -c -; sh -n $f; sh $f"
if errorlevel 1 (echo Ошибка установки или SSH. & pause & exit /b 1)
echo MANA - http://192.168.10.1:7788
pause
