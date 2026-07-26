type GalleryValue = {
  heading?: string | null;
  images: { url: string; alt: string; width: number; height: number }[];
};

export default function Gallery({ value }: { value: GalleryValue }) {
  return (
    <section className="block-gallery">
      {value.heading && <h2>{value.heading}</h2>}
      <div className="block-gallery__grid">
        {value.images?.map((img, i) => (
          // ponytail: plain <img>. next/image would need remotePatterns for the
          // media host and buys little here -- Wagtail already emits a sized
          // rendition. Switch if you want automatic AVIF/WebP.
          // eslint-disable-next-line @next/next/no-img-element
          <img
            key={i}
            src={img.url}
            alt={img.alt}
            width={img.width}
            height={img.height}
            loading="lazy"
          />
        ))}
      </div>
    </section>
  );
}
