@echo off
rem Vocabigo videolarini GitHub'dan cekip HEDEF klasorune kopyalar (sadece yeni/degisen mp4).
rem Kullanim: cift tikla ya da Windows Gorev Zamanlayici ile her 30 dakikada bir calistir.
rem HEDEF'i kendi klasorune gore degistir.
set HEDEF=%USERPROFILE%\Videos\Vocabigo
set REPO=%USERPROFILE%\vocabigo-repo
set DAL=claude/vocabigo-hyperframes-setup-tifniq
set URL=https://github.com/applicaforce-cpu/vocabigo.git

if not exist "%REPO%\.git" git clone -b %DAL% %URL% "%REPO%"
cd /d "%REPO%" || exit /b 1
git pull origin %DAL%
if not exist "%HEDEF%" mkdir "%HEDEF%"
rem Her video klasoru 01-..13-.. ile baslar; assets icindeki ham kayitlar alinmaz.
for /d %%D in (0* 1* 2* 3*) do robocopy "%%D" "%HEDEF%" *.mp4 /NFL /NDL /NJH /NJS /NP
echo Bitti: %HEDEF%
