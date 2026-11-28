CREATE TABLE IF NOT EXISTS tarefas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo     TEXT    NOT NULL CHECK (length(titulo) BETWEEN 1 AND 200),
    concluida  INTEGER NOT NULL DEFAULT 0 CHECK (concluida IN (0, 1)),
    criada_em  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f', 'now'))
);
