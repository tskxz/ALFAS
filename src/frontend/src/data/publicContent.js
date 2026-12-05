export const demoHealthAreas = [
  {
    id: 1,
    title: "Saúde mental",
    subtitle: "Cuidar também é falar",
    description:
      "Aprende a reconhecer emoções, gerir o stress e encontrar apoio quando precisas.",
    icon: "◌",
    accent: "lilac",
    resource_count: 12,
  },
  {
    id: 2,
    title: "Alimentação",
    subtitle: "Energia para todos os dias",
    description:
      "Descobre como fazer escolhas equilibradas e criar uma relação positiva com a comida.",
    icon: "✳",
    accent: "lime",
    resource_count: 9,
  },
  {
    id: 3,
    title: "Sono e descanso",
    subtitle: "Uma boa noite faz diferença",
    description:
      "Percebe o que influencia o sono e cria hábitos que ajudam o corpo e a mente a recuperar.",
    icon: "☾",
    accent: "blue",
    resource_count: 7,
  },
  {
    id: 4,
    title: "Corpo e relações",
    subtitle: "Crescer com confiança",
    description:
      "Informação clara sobre desenvolvimento, respeito, consentimento e relações saudáveis.",
    icon: "♡",
    accent: "peach",
    resource_count: 8,
  },
  {
    id: 5,
    title: "Atividade física",
    subtitle: "Mexer o corpo, sentir a diferença",
    description:
      "Explora formas simples de incluir movimento na rotina e cuidar da tua saúde.",
    icon: "↗",
    accent: "mint",
    resource_count: 6,
  },
  {
    id: 6,
    title: "Prevenção e autocuidado",
    subtitle: "Pequenos gestos, mais saúde",
    description:
      "Conhece práticas de prevenção e aprende a tomar decisões informadas sobre a tua saúde.",
    icon: "✦",
    accent: "yellow",
    resource_count: 10,
  },
];

export const demoNews = [
  {
    id: 1,
    title: "Pausa também é progresso: aprender a cuidar da saúde mental",
    description:
      "Entre aulas, prazos e tantas notificações, parar um pouco pode ser o primeiro passo para recuperar o equilíbrio. Reunimos estratégias simples para o dia a dia.",
    author: "Equipa ALFAS",
    news_date: "2026-11-18T10:00:00",
    healtharea_id: 1,
    healtharea_title: "Saúde mental",
    accent: "lilac",
    featured: true,
    read_time: "5 min de leitura",
  },
  {
    id: 2,
    title: "O que significa, afinal, ter uma alimentação equilibrada?",
    description:
      "Não há pratos perfeitos nem regras iguais para toda a gente. Falamos de variedade, de contexto e de construir hábitos sustentáveis.",
    author: "Marta Silva",
    news_date: "2026-11-06T09:30:00",
    healtharea_id: 2,
    healtharea_title: "Alimentação",
    accent: "lime",
    read_time: "4 min de leitura",
  },
  {
    id: 3,
    title: "Sono: porque é que descansar também faz parte de estudar",
    description:
      "O descanso ajuda a consolidar aprendizagens e a regular a energia. Conhece algumas ideias para uma rotina de sono mais tranquila.",
    author: "Equipa ALFAS",
    news_date: "2026-10-24T11:00:00",
    healtharea_id: 3,
    healtharea_title: "Sono e descanso",
    accent: "blue",
    read_time: "3 min de leitura",
  },
  {
    id: 4,
    title: "Movimento à tua maneira: encontrar uma atividade de que gostas",
    description:
      "Dançar, caminhar ou jogar com amigos: há muitas formas de incluir atividade física na semana, sem que tenha de parecer uma obrigação.",
    author: "João Pereira",
    news_date: "2026-10-10T14:00:00",
    healtharea_id: 5,
    healtharea_title: "Atividade física",
    accent: "mint",
    read_time: "4 min de leitura",
  },
];

export const demoActivities = [
  {
    id: 1,
    title: "Menos stress, mais equilíbrio",
    description:
      "Um webinar prático para reconhecer sinais de stress e experimentar estratégias de gestão emocional que podes levar para a tua rotina.",
    activity_datetime: "2027-01-19T17:30:00",
    activity_type: "Webinar",
    healtharea_id: 1,
    healtharea_title: "Saúde mental",
    duration: "60 minutos",
  },
  {
    id: 2,
    title: "À descoberta do prato equilibrado",
    description:
      "Workshop participativo sobre escolhas alimentares, leitura de rótulos e ideias simples para refeições do dia a dia.",
    activity_datetime: "2027-01-27T15:00:00",
    activity_type: "Workshop",
    healtharea_id: 2,
    healtharea_title: "Alimentação",
    duration: "90 minutos",
  },
  {
    id: 3,
    title: "Dormir melhor: hábitos que ajudam",
    description:
      "Uma conversa aberta sobre sono, ecrãs e rotinas, com espaço para perguntas e sugestões práticas.",
    activity_datetime: "2027-02-11T18:00:00",
    activity_type: "Webinar",
    healtharea_id: 3,
    healtharea_title: "Sono e descanso",
    duration: "45 minutos",
  },
  {
    id: 4,
    title: "Relações com respeito",
    description:
      "Atividade de grupo para conversar sobre limites, comunicação e o que torna uma relação saudável.",
    activity_datetime: "2027-02-24T14:30:00",
    activity_type: "Workshop",
    healtharea_id: 4,
    healtharea_title: "Corpo e relações",
    duration: "90 minutos",
  },
];
