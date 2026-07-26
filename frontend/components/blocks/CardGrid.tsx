type Card = {
  title: string;
  description?: string | null;
  image?: { url: string; alt: string } | null;
  icon_name?: string | null;
  link_url?: string | null;
};

type CardGridValue = { heading?: string | null; cards: Card[] };

export default function CardGrid({ value }: { value: CardGridValue }) {
  return (
    <section className="block-card-grid">
      {value.heading && <h2>{value.heading}</h2>}
      <div className="block-card-grid__grid">
        {value.cards?.map((card, i) => (
          <div className="card" key={i}>
            {card.image && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={card.image.url} alt={card.image.alt} className="card__image" />
            )}
            <h3>{card.title}</h3>
            {card.description && <p>{card.description}</p>}
            {card.link_url && <a href={card.link_url}>Learn more</a>}
          </div>
        ))}
      </div>
    </section>
  );
}
