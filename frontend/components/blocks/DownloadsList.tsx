type DownloadsValue = {
  heading: string;
  category?: string | null;
  // Resolved server-side by DownloadsListBlock.get_api_representation.
  files: { id: number; title: string; description: string; url: string }[];
};

export default function DownloadsList({ value }: { value: DownloadsValue }) {
  return (
    <section className="block-downloads">
      <h2>{value.heading}</h2>
      <ul className="block-downloads__list">
        {value.files?.length ? (
          value.files.map((file) => (
            <li key={file.id}>
              <div className="block-downloads__meta">
                <strong>{file.title}</strong>
                {file.description && <span>{file.description}</span>}
              </div>
              {/* Served by Django so the download counter still increments. */}
              <a href={file.url}>Download</a>
            </li>
          ))
        ) : (
          <li>No files available yet.</li>
        )}
      </ul>
    </section>
  );
}
