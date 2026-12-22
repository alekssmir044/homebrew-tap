# alexfetch для Homebrew

`alexfetch` выводит сводку Fastfetch с вращающейся фигурой из символов Unicode. Эта сборка предназначена для macOS на Apple Silicon с Terminal.app и zsh.

## Установка

На Mac с [Homebrew](https://brew.sh/) выполни

```sh
brew install alekssmir044/tap/alexfetch
alexfetch
```

Homebrew сам подключит tap и установит [Fastfetch](https://formulae.brew.sh/formula/fastfetch), если его ещё нет. Вход в GitHub не требуется. Установка оставляет профиль zsh без изменений. По умолчанию исполняемый файл показывает статичную сводку.

## Вращение в zsh

Для анимации в текущей вкладке выполни команды по очереди

```zsh
source "$(brew --prefix)/opt/alexfetch/share/alexfetch/init.zsh"
alexfetch
```

Фигура продолжает вращаться, пока ты набираешь команду. Первый Enter останавливает движение. Ещё один вызов `alexfetch` обновит данные и запустит анимацию. Для начала попробуй окно 120×32. В тесном окне программа отдаёт приоритет тексту.

Чтобы подключить анимацию и автоматически показывать сводку в каждой новой вкладке, добавь в конец `~/.zshrc` строку, которую напечатает `brew info alekssmir044/tap/alexfetch`. Для стандартного расположения Homebrew на Apple Silicon она выглядит так

```zsh
if [[ -r "/opt/homebrew/opt/alexfetch/share/alexfetch/autostart.zsh" ]]; then source "/opt/homebrew/opt/alexfetch/share/alexfetch/autostart.zsh"; fi
```

Для анимации только по команде замени в этой строке `autostart.zsh` на `init.zsh`. Используй только один способ подключения. Если в профиле уже есть блок `# >>> alexfetch >>>` от автономного установщика, сначала отключи прежнюю установку. Команда `whence -v alexfetch` поможет проверить, какая версия активна.

## Обновление и удаление

```sh
brew update
brew upgrade alekssmir044/tap/alexfetch
```

При удалении убери свою строку подключения из профиля, если добавлял, и выполни

```sh
brew uninstall alekssmir044/tap/alexfetch
```

Открой новую вкладку, чтобы очистить уже загруженные функции. Если этот tap больше не нужен, выполни `brew untap alekssmir044/tap`.

## Сборка и проверки

[Формула](Formula/alexfetch.rb) берёт готовую сборку из [Packages](Packages/) в этом же tap и сверяет SHA-256. Ревизия `1.0.0-rc.1_1` включает исправление мерцания курсора в Terminal.app. Команда `alexfetch --version` показывает версию программы без номера ревизии Homebrew.

В архиве сохранены оба файла условий использования. Общий код доступен под MIT. Фигура и её реализация разрешены только в составе alexfetch. Сборка не имеет подписи Developer ID и нотариального заверения Apple.

[GitHub Actions](https://github.com/alekssmir044/homebrew-tap/actions/workflows/test.yml) проверяет установку на чистой машине с Apple Silicon, версию, зависимость от Fastfetch, две конфигурации zsh, ввод кириллицы во время анимации, остановку по Enter и удаление.
