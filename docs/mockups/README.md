# Mockups

Redesign responsivo **adotado** em 2026-11-28 (US-010 a US-013, RNF-015, RNF-016, ADR-0010 a ADR-0012). É a referência visual da interface; divergências intencionais estão listadas abaixo.

- `desktop.dc.html` — tela principal, 1280×820 (layout a partir de 768 px de largura).
- `mobile.dc.html` — tela principal, 390×844 (layout abaixo de 768 px).
- Canvas original: https://claude.ai/artifact/FTX9WfJc5VTunC8Y9YhQev

Os arquivos são componentes do editor de design (formato `.dc.html`) e servem só como referência visual: nada deles é copiado para produção (usam estilos inline, Google Fonts e JS do editor, proibidos pela CSP).

Divergências intencionais em relação aos mockups:

- "Progresso de hoje" vira "Progresso" (concluídas de total), com `<progress>`; o contador "N tarefas pendentes" (US-007) aparece dentro do card de progresso.
- O `h1` segue o filtro ("Todas as tarefas", "Tarefas pendentes", "Tarefas concluídas") também no mobile; a marca "Tarefas" fica fora do `h1`.
- Filtros são links com `aria-current="page"`, não `role="tab"`.
- Botões de ícone usam texto visualmente oculto em vez de `aria-label`.
- Fontes Inter e Space Grotesk auto-hospedadas em `src/todo/static/fonts/`; cor de destaque fixa `#4F46E5`.
- No mobile, "Limpar concluídas" fica ao fim da lista; edição, paginação, lista vazia, erro e páginas 404/413 seguem o mesmo sistema visual.
