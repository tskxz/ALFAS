# Guia de estilo web

Este guia define as regras visuais para manter a plataforma ALFAS coerente, legível e acessível. A fonte oficial é o protótipo de alta fidelidade (`docs/prototipo/Protótipo-Alphas.pdf`), em especial a página "ALFAS / Sistema de interface".

Para separar o que vem do protótipo do que é proposta deste guia, os valores estão marcados assim:

- **Oficial:** valor definido ou usado no protótipo. É o valor a usar na implementação.
- **Recomendação:** ajuste de acessibilidade que não existe no protótipo. Aplica-se quando o valor oficial não cumpre o contraste WCAG AA, ou quando o protótipo não define o caso.

## 1. Princípios

- Usar cor, tipografia e componentes de forma consistente em todas as páginas.
- Dar prioridade à legibilidade e à navegação por teclado, sobretudo porque a plataforma se destina também a estudantes.
- Usar cor como reforço, nunca como único meio de transmitir estado ou significado.
- Preferir os tokens e dimensões deste guia a valores locais novos. Exceções devem ser justificadas pelo conteúdo ou contexto.

## 2. Paleta de cores

| Papel | Token sugerido | Cor | Origem | Utilização |
| --- | --- | --- | --- | --- |
| Títulos e navegação | `ink` | `#153D5B` | Oficial | Texto principal, títulos, navegação e números de métricas |
| Ações | `blue` | `#2E83A8` | Oficial | Botões principais, links, etiquetas de secção e seleção |
| Progresso e sucesso | `teal` | `#55B8AD` | Oficial | Barras de progresso, gráficos e estados concluídos |
| Destaques pontuais | `coral` | `#F39A78` | Oficial | Realces pontuais e decoração; uso raro |
| Fundos | `paper` | `#F3F7F9` | Oficial | Fundo geral de páginas e secções |
| Superfície | `white` | `#FFFFFF` | Oficial | Cartões, campos, barras de navegação e modais |
| Texto secundário | `ink-soft` | `#526E80` | Oficial (medido no protótipo) | Descrições, metadados e texto auxiliar |
| Contorno e trilho | `line` | `#D9E5EB` | Oficial (medido no protótipo) | Contornos de cartões e campos, trilho das barras de progresso |
| Ação acessível | `action` | `#205574` | Recomendação | Texto de links e botões com texto branco quando `#2E83A8` não atinge AA (ver contraste) |

As cores marcadas como "medido no protótipo" não estão na legenda de cores da página "Sistema de interface", mas são as que o protótipo usa de forma consistente em todos os ecrãs.

### Estados de feedback

| Estado | Título | Texto/ícone | Fundo | Origem | Utilização |
| --- | --- | --- | --- | --- | --- |
| Sucesso | `#153D5B` | `#526E80` | `#E8F5F2` | Oficial | Confirmações e operações concluídas |
| Erro | `#153D5B` | `#526E80` | `#FFF1EB` | Oficial | Erros de validação e operações falhadas |
| Vazio | `#153D5B` | `#526E80` | `#FFFFFF` | Oficial | Listas ou áreas ainda sem conteúdo |
| Aviso | `#7A4B00` | `#7A4B00` | `#FFF3CC` | Recomendação | Atenção necessária, sem indicar falha (não existe no protótipo) |
| Informação | `#205574` | `#205574` | `#F3F7F9` | Recomendação | Informação neutra (não existe no protótipo) |

No protótipo, o estado é dado pelo fundo e pelo título ("Erro", "Sucesso", "Vazio"). Como recomendação de acessibilidade, o estado nunca deve depender só da cor de fundo: manter um título ou mensagem explícita e, quando útil, um ícone (`CircleCheck`, `CircleX`).

### Contraste WCAG

Os rácios abaixo foram calculados segundo a fórmula de luminância relativa WCAG. Para conformidade WCAG 2.1 AA, texto normal necessita de pelo menos **4,5:1**; texto grande (a partir de 24 px normal ou 18,66 px a negrito) necessita de **3:1**. Componentes e indicadores gráficos essenciais necessitam de **3:1** face às cores adjacentes.

| Primeiro plano | Fundo | Rácio | Resultado para texto normal |
| --- | --- | ---: | --- |
| `#153D5B` | `#FFFFFF` | 11,35:1 | AA |
| `#153D5B` | `#F3F7F9` | 10,53:1 | AA |
| `#153D5B` | `#E8F5F2` | 10,15:1 | AA |
| `#153D5B` | `#FFF1EB` | 10,29:1 | AA |
| `#526E80` | `#FFFFFF` | 5,38:1 | AA |
| `#526E80` | `#F3F7F9` | 4,99:1 | AA |
| `#205574` | `#FFFFFF` | 8,04:1 | AA |
| `#205574` | `#F3F7F9` | 7,46:1 | AA |
| `#7A4B00` | `#FFF3CC` | 6,68:1 | AA |
| `#2E83A8` | `#FFFFFF` | 4,26:1 | Não conforme (só texto grande) |
| `#2E83A8` | `#F3F7F9` | 3,95:1 | Não conforme (só texto grande) |
| `#FFFFFF` | `#2E83A8` | 4,26:1 | Não conforme (só texto grande) |
| `#FFFFFF` | `#55B8AD` | 2,37:1 | Não conforme |
| `#FFFFFF` | `#F39A78` | 2,16:1 | Não conforme |
| `#153D5B` | `#55B8AD` | 4,78:1 | AA |
| `#55B8AD` | `#D9E5EB` | 1,85:1 | Não conforme como indicador gráfico |

**Oficial:** o protótipo usa texto branco sobre `#2E83A8` nos botões principais e `#2E83A8` em links e etiquetas de secção.

**Recomendação:** `#2E83A8` com texto branco ou sobre fundos claros só cumpre AA em texto grande (a partir de 24 px normal ou 18,66 px a negrito). Para texto de botão e links abaixo desse tamanho, usar `action` (`#205574`), ou manter `#2E83A8` e aumentar o texto. Teal e coral nunca levam texto branco; sobre eles, usar `ink`.

**Foco:** o protótipo mostra o foco como um contorno `#153D5B` de cerca de 3 px à volta do botão (terceiro botão da página "Sistema de interface"). Usar este contorno em todos os controlos. Não usar `line` como único indicador de foco, limite de campo ou estado.

## 3. Tipografia

### Famílias

- **Interface e texto:** `Inter`, com alternativas `Segoe UI`, `sans-serif`. Inter é a família preferida atualmente no frontend.
- **Destaques editoriais opcionais:** `Georgia`, `Times New Roman`, `serif`, apenas em citações ou palavras de destaque; não usar em controlos ou texto longo de interface.
- Não depender de fontes externas para que a interface continue funcional se Inter não estiver disponível.

### Escala tipográfica

| Estilo | Tamanho | Peso | Entrelinha | Utilização |
| --- | ---: | ---: | ---: | --- |
| Título de página | 39–58 px, fluido | 700–750 | 1,1–1,2 | Um `h1` por página |
| Título de secção | 28–38 px, fluido | 700 | 1,2–1,3 | `h2` e cabeçalhos de secção |
| Título de cartão | 19–22 px | 650–700 | 1,25–1,4 | Títulos de cartões e conteúdos |
| Corpo | 15–16 px | 400 | 1,5–1,75 | Texto principal e explicativo |
| Texto de controlo | 13–14 px | 400–650 | 1,4–1,5 | Labels, botões e campos |
| Auxiliar | 12–13 px | 400 | 1,4–1,5 | Ajuda e metadados; nunca informação essencial abaixo de 12 px |
| Microtexto | 10–11 px | 600–800 | 1,4–1,5 | Etiquetas curtas e decorativas, apenas se dispensáveis |

Usar pesos 400 para corpo, 600–700 para ênfase e 700–800 para títulos curtos. Reservar espaçamento de letras amplo e maiúsculas para etiquetas breves. Evitar texto corrido em maiúsculas e parágrafos com entrelinha inferior a 1,5.

### Espaçamento e forma

Usar uma escala base de 4 px: `4, 8, 12, 16, 24, 32, 48, 64, 80`. Manter os espaçamentos internos relacionados com o conteúdo; preferir 16–24 px em cartões e 8–12 px entre label e campo. Usar cantos de 8–10 px em controlos, 12–16 px em cartões e 24 px em cartões de autenticação. Garantir áreas de interação de pelo menos 44 × 44 px sempre que possível.

## 4. Iconografia

- Usar ícones vetoriais de traço, consistentes entre si, com espessura visual uniforme (cerca de 2 px), cantos simples e alinhamento ótico.
- Conjunto funcional recomendado: início (`House`), áreas de saúde (`HeartPulse`), notícias (`Newspaper`), agenda (`CalendarDays`), conta (`UserRound`), pesquisa (`Search`), informação (`Info`), sucesso (`CircleCheck`), aviso (`TriangleAlert`), erro (`CircleX`), fechar (`X`), avançar (`ChevronRight`) e ligação externa (`ArrowUpRight`). Os nomes correspondem aos ícones Lucide; adotar uma única biblioteca ou SVGs equivalentes, sem misturar estilos.
- Usar 20 px em controlos e navegação, 24 px em ações de destaque. Alinhar pelo centro ótico e manter `currentColor` para herdar a cor acessível do contexto.
- Ícones decorativos devem ser ocultos das tecnologias de apoio (`aria-hidden="true"`). Ícones que sejam a única representação de uma ação precisam de nome acessível (por exemplo, `aria-label`) e foco visível. Não usar emoji como substituto de ícone funcional.
- Símbolos de estado devem acompanhar texto explícito; não depender apenas da forma ou cor do ícone.

## 5. Componentes essenciais

### Botões

- Ação principal (oficial): fundo `blue` (`#2E83A8`), texto branco, peso 600–700, altura mínima 48 px e raio de 8–10 px. Recomendação: em texto pequeno, usar fundo `action` (`#205574`) para cumprir AA.
- Ação secundária (oficial): fundo branco, texto `ink`, contorno `line`; não competir visualmente com a ação principal.
- Etiqueta de estado (oficial): pílula com fundo `#E8F5F2`, contorno `line`, texto `ink` e ícone de visto, por exemplo "✓ Concluído".
- Estados: `hover` com alteração subtil de fundo, `focus-visible` com contorno de 3 px, `active` claramente distinguível e `disabled` com indicação visual e atributo `disabled`. Nunca remover o foco sem substituição.
- Usar `<button>` para ações e links para navegação. O rótulo deve descrever o resultado, não apenas “Clique aqui”.

### Campos de formulário

- Associar sempre um `<label>` visível ao campo. Placeholders são exemplos, não substitutos do label.
- Altura mínima recomendada de 48 px, texto de 14–16 px, fundo branco, contorno neutro e raio de 8–10 px.
- Focus: contorno de alto contraste, sem depender apenas de uma sombra subtil. Erro: texto explicativo junto ao campo, cor de erro e associação programática (por exemplo, `aria-describedby` e `aria-invalid="true"`).
- Não comunicar erros apenas pela cor; preservar os valores introduzidos e indicar como corrigir o problema.

### Cartões

- Usar superfície branca ou tonalidade clara, contorno discreto, raio de 12–16 px e espaçamento interno de 16–24 px.
- Manter hierarquia clara entre título, descrição, metadados e ação. Se todo o cartão for interativo, disponibilizar um único destino claro e foco visível.
- As cores de categorias podem variar como decoração, desde que texto e ícones cumpram contraste AA no fundo usado.

### Modais

- Usar para uma decisão ou tarefa que exija atenção imediata; não usar para conteúdo que possa estar integrado na página.
- Apresentar título, contexto e ações explícitas. A ação principal deve ser clara; fechar/cancelar não pode causar perda de dados sem confirmação.
- Implementar semântica de diálogo modal, nome acessível, foco inicial adequado, contenção do foco no diálogo, fecho por `Escape` quando seguro e devolução do foco ao elemento que o abriu.
- Incluir fundo de sobreposição suficiente para separar o diálogo sem ocultar o conteúdo; em ecrãs pequenos, ocupar a largura disponível com margens seguras e permitir scroll do conteúdo.

### Barras de navegação

- Manter posição e ordem consistentes entre páginas, com nomes de navegação acessíveis (por exemplo, “Navegação principal” e “Navegação de rodapé”).
- Indicar a página atual com mais do que cor: usar `aria-current="page"` e um indicador visual persistente, como sublinhado ou realce.
- Garantir foco visível, ordem de teclado previsível e alvos de toque de pelo menos 44 × 44 px sempre que possível.
- Em ecrãs estreitos, adaptar o layout sem esconder destinos essenciais; qualquer menu recolhível deve ter controlo identificado, estado expandido comunicado e navegação por teclado.

### Barras de progresso

- Oficial: trilho `line` (`#D9E5EB`), preenchimento `teal` (`#55B8AD`), altura de cerca de 8 px e cantos arredondados, dentro de um cartão branco.
- Mostrar sempre o valor em texto junto à barra, como no protótipo: "O teu progresso · 60%".
- Recomendação: o contraste entre teal e o trilho é baixo (1,85:1), por isso a percentagem em texto é obrigatória. Usar `role="progressbar"` com `aria-valuenow`, `aria-valuemin` e `aria-valuemax`.

### Filtros e pesquisa

- Oficial: campo de pesquisa com label visível por cima ("Pesquisar formações", "Pesquisar utilizadores") e filtros como botões de seleção brancos com o valor atual e uma seta: "Categoria: todas", "Tema: todos", "Destinatários: todos", "Período: novembro de 2026", "Permissão: todas".
- Os filtros ficam na mesma linha que a pesquisa em desktop e empilham em mobile.
- Mostrar o número de resultados por baixo dos filtros, por exemplo "3 formações disponíveis".
- Recomendação: usar `<select>` ou um botão com `aria-expanded`, e anunciar a alteração do número de resultados.

### Cartões de métricas

- Oficial: cartão branco com contorno `line`. Por cima, o nome da métrica em `ink-soft`; ao meio, o número grande em `ink` a negrito; por baixo, o contexto em `ink-soft` ("Total de contas", "312 / 486 inscrições").
- Na área do estudante, os números têm dois dígitos ("01", "02"); na administração, usam separador de milhares com espaço ("1 240") e vírgula decimal ("64,2%").
- Em desktop ficam em grelha de 3 ou 4 colunas; em mobile, numa coluna.

### Gráficos de barras

- Oficial: barras horizontais `teal` sobre trilho `line`, com o rótulo à esquerda ("Semana 1") e o valor à direita, a negrito. Por cima, o período e o total ("Novembro de 2026 · Total: 312").
- Recomendação: o valor em texto é obrigatório, porque a barra sozinha não chega para leitores de ecrã nem para baixo contraste.

### Tabelas e listas de dados

- Oficial: na administração, as listas são linhas dentro de um cartão branco: nome a negrito e email por baixo, seguidos dos controlos da linha ("Utilizador ▾", "Guardar permissão"). A lista de conteúdos segue o mesmo padrão, com tipo, título, data de atualização e ação "Editar".
- Recomendação: em desktop, implementar como `<table>` com cabeçalhos (`<th scope="col">`); em mobile, cada linha passa a cartão. Cada ação deve ter um nome acessível com o item, por exemplo `aria-label="Guardar permissão de Ana Silva"`.

### Permissões

- Oficial: a permissão de cada utilizador muda num seletor ("Utilizador", "Gestor", "Administrador") e grava-se com o botão secundário "Guardar permissão" da mesma linha.
- Oficial: o cartão "Permissões por papel" descreve cada papel com o nome a negrito em `ink` e o que pode fazer em `ink-soft`.
- Na navegação, cada papel vê só as suas secções: visitante (Início, Formações, Biblioteca, Agenda), utilizador (O meu painel, Formações, Biblioteca, Conquistas) e gestor/administrador (Conteúdos, Questionários, Utilizadores, Métricas).
- Recomendação: mostrar uma mensagem de confirmação depois de guardar e pedir confirmação antes de retirar permissões de administrador.

### Estados vazios

- Oficial: cartão branco com título em `ink` ("Vazio") e uma frase em `ink-soft` que diz o que falta e o próximo passo, por exemplo "Ainda não tens certificados. Conclui uma formação."
- A frase deve convidar à ação, não pedir desculpa. Quando houver uma ação óbvia, juntar um botão secundário para ela.

## 6. Lista de verificação

- [ ] Texto normal atinge contraste de 4,5:1 e texto grande, 3:1.
- [ ] Foco, estados e controlos essenciais têm indicador visual percetível e não dependem apenas da cor.
- [ ] Interface utilizável por teclado, com nomes acessíveis e foco numa ordem lógica.
- [ ] Campos têm labels; erros e estados incluem texto descritivo.
- [ ] Ícones, botões, cartões, modais e navegação seguem as regras acima em desktop e dispositivos móveis.
- [ ] Cores, barras de progresso, filtros, métricas, tabelas, permissões e estados vazios usam os valores oficiais do protótipo, e cada desvio está marcado como recomendação.
