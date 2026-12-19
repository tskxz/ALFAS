import { PublicLayout } from "../layouts/PublicLayout";
import { HighlightCard } from "../components/PublicCards";
import { HomeHero, HomeQuote, SectionHeading } from "../components/PublicComponents";

const highlights = [
  {
    number: "01",
    title: "Áreas de saúde",
    description: "Explora temas importantes para o teu bem-estar, com informação clara e acessível.",
    to: "/areas-de-saude",
    label: "Descobrir temas",
    tone: "lilac",
  },
  {
    number: "02",
    title: "Notícias",
    description: "Lê artigos e ideias que ajudam a compreender melhor a saúde e o dia a dia.",
    to: "/noticias",
    label: "Ler artigos",
    tone: "lime",
  },
  {
    number: "03",
    title: "Agenda",
    description: "Encontra webinars e workshops para aprender, conversar e participar.",
    to: "/agenda",
    label: "Ver atividades",
    tone: "blue",
  },
];

export default function Home() {
  return (
    <PublicLayout>
      <main id="main-content">
        <HomeHero />

        <section className="section-wrap home-discover" aria-labelledby="discover-heading">
          <SectionHeading
            eyebrow="O que podes encontrar"
            title="Começa pela tua curiosidade"
            id="discover-heading"
          />
          <div className="highlight-grid">
            {highlights.map((item) => (
              <HighlightCard item={item} key={item.number} />
            ))}
          </div>
        </section>
        <HomeQuote
          quote="Perceber melhor a saúde é o primeiro passo para cuidar melhor de nós."
          eyebrow="Aprender hoje para cuidar melhor amanhã"
        />
      </main>
    </PublicLayout>
  );
}