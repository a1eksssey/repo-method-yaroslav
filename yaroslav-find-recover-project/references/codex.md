# Настройки и команды Codex

Сведения по документации и коду Codex 0.180.0 на 29.12.2026. В живом приложении, включая Windows и русские названия пунктов, не проверено. Подсказки для запуска также есть в [PODGOTOVKA.md](https://github.com/a1eksssey/repo-method-yaroslav/blob/v0.7/PODGOTOVKA.md) и [INSTALL](../INSTALL.md).

- [Режимы доступа](https://learn.chatgpt.com/docs/permission-modes) и [границы защиты](https://learn.chatgpt.com/docs/agent-approvals-security): вместо Approve for me — Ask for approval (спрашивать владельца); Full access не включать. Во всех подключённых папках возможна запись без вопроса, возможно чтение вне папок. На Windows охват чтения может быть уже. Для осмотра в терминале: `codex --sandbox read-only --ask-for-approval on-request`.
- [Правила проекта](https://learn.chatgpt.com/docs/agent-configuration/agents-md) читаются до чата. Сначала пройдите шаги 1–2 PODGOTOVKA.md методики, включая [проверку даже пустой первой папки без Codex](safety.md#до-открытия-первой-папки); при сомнении не открывайте. По шагу 3 добавьте только очищенную рабочую копию второй, не оригинал, резервную или непроверенную папку. Из [второй папки](https://learn.chatgpt.com/docs/projects) правила, навыки и настройки не загружаются автоматически: по шагу 4 вставьте весь текст нового чата из PODGOTOVKA.md.
- [Навыки](https://learn.chatgpt.com/docs/build-skills): приложение — `@`; терминал или редактор — `$`, в терминале список `/skills`. Пользовательские папки навыков — `~/.agents/skills`. Два одинаковых имени не объединяются.
- [Дополнения](https://learn.chatgpt.com/docs/plugins): в приложении Plugins → Installed и Skills, в терминале `/plugins`, `/skills` и `/mcp`. Список компонентов не доказывает, что они выполняли задачи.

Если кнопки выглядят иначе, объясни смысл настройки и спроси, что человек видит. Не предлагай открывать проект до выбора безопасного режима.
