/**
 * The API already ran this through Wagtail's expand_db_html, so it is the same
 * trusted, editor-authored HTML the |richtext filter used to emit. It is not
 * visitor input.
 */
export default function RichText({ value }: { value: string }) {
  return (
    <section
      className="block-richtext"
      dangerouslySetInnerHTML={{ __html: value }}
    />
  );
}
