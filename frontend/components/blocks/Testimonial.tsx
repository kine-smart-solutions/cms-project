type TestimonialValue = {
  quote: string;
  author_name: string;
  author_role?: string | null;
};

export default function Testimonial({ value }: { value: TestimonialValue }) {
  return (
    <section className="block-testimonial">
      <blockquote>
        <p>&ldquo;{value.quote}&rdquo;</p>
        <footer>
          <strong>{value.author_name}</strong>
          {value.author_role && <span>{value.author_role}</span>}
        </footer>
      </blockquote>
    </section>
  );
}
