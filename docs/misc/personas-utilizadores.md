# Personas e percursos de utilização — ALFAS

## Objetivo e âmbito

Este documento descreve duas personas de referência para orientar decisões de UX na plataforma ALFAS: um estudante do ensino secundário e um gestor de conteúdos com responsabilidades de docência/formação. Inclui os seus objetivos, motivações, necessidades, dificuldades e percursos pretendidos.

As personas são **hipóteses de design**, construídas a partir dos atores, requisitos e fluxos visuais do protótipo do ALFAS; não representam entrevistas nem investigação de campo já realizada. Idades, comportamentos e dificuldades individuais devem ser validados com estudantes, docentes e gestores reais. O protótipo mostra a experiência pretendida, não garante que todas as etapas estejam já implementadas.

## Persona 1 — estudante do ensino secundário

### Perfil

**Nome fictício:** Beatriz Martins  
**Idade de referência:** 16 anos  
**Contexto:** aluna do 11.º ano em Portugal; usa a plataforma para aprender sobre temas de saúde no seu próprio ritmo e apoiar atividades escolares.  
**Dispositivo provável:** telemóvel como acesso principal, com computador disponível para tarefas mais longas.  
**Literacia digital:** utiliza aplicações e conteúdos online com frequência, mas pode precisar de ajuda para avaliar a qualidade de informação de saúde.  
**Acesso:** utilizadora registada; se for menor de 18 anos, o registo depende do consentimento parental conforme o fluxo definido.

### Motivações e objetivos

- Encontrar informação de saúde credível, atual e compreensível, sem ter de distinguir sozinha entre fontes fiáveis e desinformação.
- Aprender conteúdos úteis para as suas decisões quotidianas e para a escola, sem precisar de conhecimentos clínicos prévios.
- Conseguir estudar em etapas curtas, perceber o que já aprendeu e retomar uma formação mais tarde.
- Ver a sua evolução entre o diagnóstico inicial e a avaliação final; obter reconhecimento pelo esforço através de badges ou certificado quando aplicável.
- Sentir que os seus dados e a sua privacidade são tratados com respeito.

### Necessidades

- Linguagem clara, não alarmista, adequada a diferentes níveis de conhecimento e sem excesso de jargão.
- Navegação simples e responsiva, com conteúdos e ações legíveis num ecrã pequeno.
- Indicação explícita do percurso: diagnóstico, materiais formativos, avaliação final e resultados.
- Feedback útil sobre respostas e progresso, sem transformar uma nota numa avaliação pessoal.
- Rótulos claros, foco de teclado visível, bom contraste e alternativas textuais a informação transmitida apenas por imagens ou ícones.
- Informação transparente sobre registo e consentimento parental quando aplicável.

### Dificuldades e frustrações a validar

- Pode desconfiar da fiabilidade de conteúdos de saúde que encontra online ou ter dificuldade em reconhecer fontes credíveis.
- Termos técnicos, instruções longas ou questionários sem contexto podem interromper a aprendizagem.
- Um fluxo de registo extenso, especialmente o passo de consentimento, pode gerar dúvidas sobre o que acontece aos seus dados.
- Acesso móvel, tempo limitado ou ligação instável podem dificultar a conclusão de materiais longos.
- Uma pontuação baixa, ou a ausência de explicação sobre os resultados, pode desmotivar em vez de indicar o que rever.

### Critérios pessoais de sucesso

- Consegue encontrar um tema relevante e compreender o que precisa de fazer a seguir.
- Completa o diagnóstico, consulta os conteúdos e chega à avaliação final sem perder o seu progresso.
- Percebe se evoluiu e consegue identificar o que aprendeu, para além de ver apenas uma classificação.
- Sabe onde consultar os seus resultados, badges e certificados disponíveis.

### Cenário de utilização

Beatriz pesquisa uma formação pelo título ou palavra-chave e pode filtrar por tema e destinatários. Na página da formação, consulta os objetivos, a duração, os módulos e os materiais antes de se inscrever. Cria uma conta escolhendo o perfil de estudante e introduz a data de nascimento; como é menor, fornece o nome e o email do responsável parental e envia o pedido de autorização. Depois de a conta ser autorizada e de iniciar sessão, responde à avaliação inicial, apresentada como um ponto de partida sem pressão e sem atribuição de badge ou certificado. Acompanha o progresso dos módulos no painel, retoma a formação e realiza a avaliação final depois de concluir os módulos. No resultado, compara a avaliação inicial e final; se obtiver pelo menos 85%, pode consultar o badge e o certificado e regressar à formação ou ao painel.

### Percurso pretendido

| Etapa | Ação e pergunta da Beatriz | Necessidade / risco de fricção | Resposta desejada da plataforma |
| --- | --- | --- | --- |
| Descoberta | Pesquisa formações e filtra por tema ou destinatários; abre uma formação. | Pode não perceber se o tema, o público ou a duração são adequados. | Mostrar título, objetivos (“O que vais aprender”), duração, número de módulos e materiais antes da inscrição. |
| Registo | Cria conta como estudante e introduz a data de nascimento. | Pode não perceber os campos ou as implicações do consentimento. | Explicar a finalidade dos dados e indicar claramente quando é necessária autorização parental. |
| Consentimento | Envia ao responsável o pedido com nome, email e confirmação de autorização. | A conta pode não ficar ativa imediatamente; falta de estado visível causa incerteza. | Confirmar que é um registo de menor, explicar que a conta só fica ativa após autorização e comunicar o estado do pedido. |
| Inscrição e avaliação inicial | Inscreve-se e responde a uma pergunta de cada vez (10 perguntas no ecrã representado). | Pode interpretar a avaliação como uma prova ou como condição de aprovação. | Apresentar a avaliação como ponto de partida “sem pressão”, com progresso visível e sem recompensa associada. |
| Aprendizagem | Acompanha módulos, vídeo e recursos de apoio; retoma onde ficou. | Pode perder-se entre módulos ou não saber o que falta para a avaliação final. | Indicar módulo atual, módulos concluídos/por iniciar, progresso e o pré-requisito para a avaliação final. |
| Avaliação final | Depois de concluir os módulos, responde à avaliação final de 10 perguntas. | Dúvidas sobre submissão, resultado ou critério de recompensa. | Explicar que a avaliação final mede o percurso e informar que 85% ou mais desbloqueia badge e certificado. |
| Resultado e conquistas | Vê a classificação, a comparação pré/pós e as opções para consultar ou descarregar o certificado. | Uma nota isolada não mostra a evolução nem indica o próximo passo. | Mostrar ambas as classificações, diferença em pontos percentuais, estado da recompensa e ações de retorno à formação/painel. |

## Persona 2 — gestor de conteúdos / docente-formador

### Perfil

**Nome fictício:** Rui Costa  
**Faixa etária ilustrativa:** 35–55 anos  
**Contexto:** docente ou profissional de saúde que colabora na preparação de formações e atua na plataforma com o papel de gestor de conteúdos (*Manager*).  
**Dispositivo provável:** computador para configurar conteúdos e analisar resultados; telemóvel para verificações rápidas.  
**Literacia digital:** intermédia; conhece a sua área e ferramentas educativas, mas precisa de fluxos administrativos previsíveis.


### Responsabilidades na plataforma

- Criar, editar e organizar recursos formativos, workshops, webinars, categorias e áreas de saúde.
- Associar recursos aos materiais e níveis de aprendizagem adequados.
- Configurar questionários de diagnóstico e finais, com perguntas, opções e respostas corretas.
- Publicar e atualizar notícias, artigos e eventos da biblioteca virtual.
- Consultar indicadores de utilização e aprendizagem, incluindo inscrições, conclusão, evolução das notas e análise por pergunta.
- Exportar registos de respostas e classificações quando necessário e autorizado.

Estas responsabilidades refletem os requisitos documentados para o papel *Manager*. O acesso a dados deve respeitar as permissões e os requisitos de proteção de dados, em especial por a plataforma incluir menores.

### Objetivos e motivações

- Disponibilizar informação de saúde rigorosa, atualizada e adequada ao público jovem.
- Criar uma formação completa sem perder a ligação entre objetivos, materiais, níveis e avaliações.
- Atualizar conteúdos e corrigir questionários com o mínimo de esforço operacional.
- Perceber se os recursos estão a ser utilizados e se os resultados indicam aprendizagem.
- Usar indicadores e exportações para decidir que conteúdos ou perguntas precisam de revisão.

### Necessidades

- Fluxos de criação e edição consistentes, com campos e estados de publicação compreensíveis.
- Uma associação visível entre cada recurso, área de saúde, níveis e questionários de diagnóstico/final.
- Revisão dos conteúdos antes de os publicar e feedback claro quando faltam dados obrigatórios.
- Métricas com definições, período e contexto explícitos; distinguir evolução, conclusão e aprovação.
- Exportações previsíveis e controlos de acesso proporcionais à sensibilidade dos dados.
- Uma interface que ajude a evitar erros em perguntas, respostas corretas, datas e publicação.

### Dificuldades e frustrações a validar

- Gerir vários tipos de conteúdo e avaliações pode tornar difícil perceber onde editar cada elemento.
- Configurações incompletas ou associação incorreta entre um questionário e um recurso podem comprometer a experiência do estudante e os resultados.
- Métricas sem definição ou contexto podem ser interpretadas incorretamente; por exemplo, o tempo entre início e avaliação não representa tempo efetivo de estudo.
- Uma exportação com dados pessoais desnecessários pode criar risco de privacidade.
- A diferença entre o papel de dinamizador/formador e as permissões do *Manager* pode não ser evidente para a equipa.

### Critérios de sucesso

- Publica ou atualiza um recurso com área temática, níveis, materiais e questionários associados corretamente.
- Consegue identificar e corrigir perguntas ou conteúdos sem duplicar trabalho nem perder informação.
- Interpreta os indicadores com as respetivas definições e reconhece as limitações dos dados.
- Exporta apenas os dados necessários e permitidos para a finalidade de análise.

### Cenário de utilização

Rui prepara uma formação sobre uma área de saúde. Na área de gestão de conteúdos, pesquisa pelo título ou palavra-chave, filtra a lista por tipo ou estado e cria ou edita uma formação, questionário, artigo, notícia ou evento. Revê o estado de publicação e a data de atualização, configura a formação e os questionários e disponibiliza o conteúdo. Depois de os estudantes usarem a plataforma, consulta métricas agregadas para acompanhar inscrições e conclusões, se a sua conta tiver essa permissão. A visão administrativa do protótipo inclui filtro por período, cartões de indicadores, conclusões semanais e distribuição por perfil; Rui usa esses dados com contexto e sem os confundir com resultados individuais. O âmbito de acesso do *Manager* a essa visão deve ser confirmado com a equipa de produto.

### Percurso pretendido

| Etapa | Ação e pergunta do Rui | Necessidade / risco de fricção | Resposta desejada da plataforma |
| --- | --- | --- | --- |
| Acesso | Inicia sessão e abre Conteúdos: “Consigo gerir o conteúdo certo?” | Papéis de docente, *Manager* e administrador podem ter permissões diferentes. | Indicar claramente o papel e as ações autorizadas. |
| Localização | Pesquisa por título/palavra-chave e filtra por tipo e estado. | Uma lista extensa dificulta encontrar rascunhos ou itens publicados. | Manter pesquisa, filtros e estados visíveis na lista de conteúdos. |
| Criação e edição | Cria ou edita formações, questionários, artigos, notícias ou eventos. | Pode não saber que tipo de conteúdo escolher ou o que falta preencher. | Identificar o tipo do item, campos necessários e estado de publicação; conservar as alterações. |
| Configuração | Associa a formação, níveis, materiais e avaliações relevantes. | Uma associação incorreta ou questionário incompleto prejudica o percurso do estudante. | Tornar as relações entre recurso, módulos e questionários explícitas e permitir revisão antes de publicar. |
| Publicação | Revê o conteúdo e verifica estado e data de atualização. | Um rascunho pode ser confundido com conteúdo publicado. | Distinguir visualmente rascunho e publicado e confirmar a ação de publicação. |
| Análise | Abre Métricas (se permitido), escolhe o período e observa indicadores agregados e conclusões semanais. | Sem definições ou permissões claras, os valores podem ser mal interpretados. | Explicar população, período e fórmula; restringir dados detalhados de acordo com o papel. |
| Revisão | Usa os indicadores para priorizar melhorias no recurso ou questionário. | Dados agregados não explicam por si só a causa de um resultado. | Permitir relacionar tendências com conteúdos, sem sugerir causalidade não demonstrada. |

## Implicações para a experiência

1. Usar linguagem simples, direta e não julgadora na área do estudante; explicar termos de saúde e de avaliação quando aparecem.
2. Tornar o percurso de aprendizagem visível, incluindo pré-requisitos, progresso, submissão e próximos passos.
3. Projetar primeiro para ecrãs móveis na área pública e garantir navegação por teclado, contraste e mensagens de estado acessíveis.
4. Separar visual e funcionalmente as tarefas de gestão de conteúdos das tarefas de análise de resultados.
5. Explicar as métricas e as suas limitações junto aos indicadores, sem sugerir conclusões que os dados não suportam.
6. Minimizar a exposição de dados pessoais em dashboards e exportações e respeitar as permissões por papel.
