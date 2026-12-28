## Fluxo de diagnóstico, conteúdo e questionário final

## Acesso ao recurso (US_C004)

```mermaid
flowchart TD
    A([Início]) --> B[Utilizador abre um recurso]
    B --> C{Diagnóstico respondido?}
    C -- Não --> D[Conteúdo e questionário final bloqueados]
    D --> E[Responder ao diagnóstico]
    C -- Sim --> F[Conteúdo disponível]
    E --> G[Guardar classificação e respostas]
    G --> F
    F --> H[Concluir níveis pela ordem apresentada]
    H --> I{Todos os níveis concluídos?}
    I -- Não --> H
    I -- Sim --> J[Questionário final disponível]
    J --> K[Responder e submeter]
    K --> L{Todas as perguntas respondidas?}
    L -- Não --> K
    L -- Sim --> M[Guardar classificação e respostas]
    M --> N([Fim])
```

As respostas são associadas à tentativa do utilizador; o estado do recurso e o
progresso de cada nível são persistidos. A API apresenta os estados disponível,
concluído e bloqueado.

## Questionário final (US_A005)

```mermaid
flowchart TD
    A([Início]) --> B[Utilizador abre o Questionário Final]
    B --> C[Sistema apresenta perguntas e opções]
    C --> D[Utilizador responde e submete]
    D --> E{Todas respondidas?}

    E -- Não --> F[Assinalar perguntas em falta]
    F --> C

    E -- Sim --> G[Calcular nota e guardar em quiz_user]
    G --> H[Obter nota do Diagnóstico]
    H --> I[Calcular ganho absoluto e normalizado]
    I --> J{Nota >= 85%?}

    J -- Sim --> K[Atribuir Badge e desbloquear Certificado]
    K --> L[Mostrar nota, evolução, badge e certificado]

    J -- Não --> M[Mostrar nota e evolução]

    L --> N([Fim])
    M --> N
```
