# Guia de estilo web

Este guia define as regras visuais recomendadas para manter a plataforma ALFAS coerente, legível e acessível. Parte da identidade já usada no frontend (azul-navy, teal, coral, Inter e cartões de cantos arredondados) e define combinações seguras para texto e controlos.

## 1. Princípios

- Usar cor, tipografia e componentes de forma consistente em todas as páginas.
- Dar prioridade à legibilidade e à navegação por teclado, sobretudo porque a plataforma se destina também a estudantes.
- Usar cor como reforço, nunca como único meio de transmitir estado ou significado.
- Preferir os tokens e dimensões deste guia a valores locais novos. Exceções devem ser justificadas pelo conteúdo ou contexto.

## 2. Paleta de cores

| Papel | Token sugerido | Cor | Utilização |
| --- | --- | --- | --- |
| Primária escura | `ink` | `#173D54` | Texto principal, títulos, navegação e botões primários |
| Primária clara | `teal` | `#55B8AD` | Superfícies de marca, ilustração e detalhes decorativos |
| Secundária | `blue` | `#2E83A8` | Elementos gráficos e superfícies; não usar com texto branco pequeno |
| Acento | `coral` | `#F39A78` | Ilustração, realces e decoração; não usar com texto branco pequeno |
| Ação acessível | `action` | `#205574` | Links e ações que precisem de uma cor azul com contraste AA |
| Texto secundário | `ink-soft` | `#526D7C` | Texto auxiliar em fundos claros |
| Fundo | `paper` | `#F5F8F8` | Fundo geral de páginas e secções |
| Superfície | `white` | `#FFFFFF` | Cartões, campos e modais |
| Contorno | `line` | `#E3EBEC` | Separadores e contornos não essenciais |

### Estados de feedback

| Estado | Texto/ícone | Fundo | Utilização |
| --- | --- | --- | --- |
| Sucesso | `#23675F` | `#EFF9F7` | Confirmações e operações concluídas |
| Aviso | `#7A4B00` | `#FFF3CC` | Atenção necessária, sem indicar falha |
| Erro | `#8C3F2A` | `#FFF6F2` | Erros de validação e operações falhadas |
| Informação | `#205574` | `#F3F7F9` | Informação neutra e avisos informativos |

Manter o texto e os ícones de estado com a cor escura indicada. O fundo colorido, por si só, não comunica o estado: incluir uma mensagem clara e, quando útil, um ícone.

### Contraste WCAG

Os rácios abaixo foram calculados segundo a fórmula de luminância relativa WCAG. Para conformidade WCAG 2.1 AA, texto normal necessita de pelo menos **4,5:1**; texto grande (a partir de 24 px normal ou 18,66 px a negrito) necessita de **3:1**. Componentes e indicadores gráficos essenciais necessitam de **3:1** face às cores adjacentes.

| Primeiro plano | Fundo | Rácio | Resultado para texto normal |
| --- | --- | ---: | --- |
| `#173D54` | `#FFFFFF` | 11,46:1 | AA |
| `#173D54` | `#F5F8F8` | 10,73:1 | AA |
| `#526D7C` | `#FFFFFF` | 5,47:1 | AA |
| `#526D7C` | `#F5F8F8` | 5,12:1 | AA |
| `#205574` | `#FFFFFF` | 8,04:1 | AA |
| `#23675F` | `#EFF9F7` | 6,16:1 | AA |
| `#7A4B00` | `#FFF3CC` | 6,68:1 | AA |
| `#8C3F2A` | `#FFF6F2` | 6,90:1 | AA |
| `#FFFFFF` | `#2E83A8` | 4,26:1 | Não conforme |
| `#FFFFFF` | `#55B8AD` | 2,37:1 | Não conforme |
| `#FFFFFF` | `#F39A78` | 2,16:1 | Não conforme |

As cores azul, teal e coral não devem ser usadas como fundo de texto branco normal. Para botões, usar `ink` ou `action` com texto branco; sobre superfícies teal ou coral, usar texto escuro e confirmar o contraste no contexto real. Não usar `line` como único indicador de foco, limite de campo ou estado. O foco recomendado é um contorno sólido `#205574` ou `#173D54`, com pelo menos 3 px e afastamento visível.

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

- Ação principal: fundo `ink`, texto branco, peso 700, altura mínima 48 px, espaçamento horizontal de 16–20 px e raio de 8–10 px.
- Ação secundária: fundo branco ou transparente, texto `action`, contorno visível; não competir visualmente com a ação principal.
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

## 6. Lista de verificação

- [ ] Texto normal atinge contraste de 4,5:1 e texto grande, 3:1.
- [ ] Foco, estados e controlos essenciais têm indicador visual percetível e não dependem apenas da cor.
- [ ] Interface utilizável por teclado, com nomes acessíveis e foco numa ordem lógica.
- [ ] Campos têm labels; erros e estados incluem texto descritivo.
- [ ] Ícones, botões, cartões, modais e navegação seguem as regras acima em desktop e dispositivos móveis.
