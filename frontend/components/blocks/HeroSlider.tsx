"use client";

import { useCallback, useEffect, useRef, useState } from "react";

type OverlayType = "none" | "color" | "gradient";

type Slide = {
  image: { url: string; alt: string; width: number; height: number };
  heading?: string | null;
  subheading?: string | null;
  overlay_type: OverlayType;
  overlay_color: string;
  overlay_color_end?: string | null;
  overlay_direction?: string | null;
  overlay_opacity: number;
};

type HeroSliderValue = {
  slides: Slide[];
  autoplay?: boolean;
  interval?: number;
};

const HEX = /^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/;

/**
 * Wagtail validates these as hex already; re-checking here means a bad value
 * can never reach a CSS declaration, it just falls back.
 */
function hexToRgba(hex: string, alpha: number): string | null {
  if (!hex || !HEX.test(hex)) return null;
  let h = hex.slice(1);
  if (h.length === 3) h = h.split("").map((c) => c + c).join("");
  const n = parseInt(h, 16);
  const [r, g, b] = [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function overlayBackground(slide: Slide): string | undefined {
  const alpha = Math.min(Math.max(slide.overlay_opacity ?? 0, 0), 100) / 100;
  const start = hexToRgba(slide.overlay_color, alpha);
  if (slide.overlay_type === "color") return start ?? undefined;
  if (slide.overlay_type === "gradient") {
    const end = hexToRgba(slide.overlay_color_end || slide.overlay_color, alpha);
    if (!start || !end) return undefined;
    const dir = slide.overlay_direction || "to bottom";
    return `linear-gradient(${dir}, ${start}, ${end})`;
  }
  return undefined; // "none"
}

export default function HeroSlider({ value }: { value: HeroSliderValue }) {
  const slides = value.slides ?? [];
  const [current, setCurrent] = useState(0);
  const [paused, setPaused] = useState(false);
  const liveRef = useRef<HTMLDivElement>(null);

  const many = slides.length > 1;
  const interval = Math.max(value.interval ?? 5, 2) * 1000;

  const go = useCallback(
    (next: number) => setCurrent((next + slides.length) % slides.length),
    [slides.length]
  );

  useEffect(() => {
    if (!many || !value.autoplay || paused) return;
    // Someone who asked the OS to reduce motion should not get a carousel
    // moving under them.
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const id = setInterval(() => setCurrent((c) => (c + 1) % slides.length), interval);
    return () => clearInterval(id);
  }, [many, value.autoplay, paused, interval, slides.length]);

  if (slides.length === 0) return null;

  return (
    <section
      className="block-hero block-hero--slider"
      aria-roledescription={many ? "carousel" : undefined}
      aria-label={many ? "Highlights" : undefined}
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocusCapture={() => setPaused(true)}
      onBlurCapture={() => setPaused(false)}
    >
      <div className="block-hero__viewport" ref={liveRef}>
        {/* Every slide is rendered server-side; only visibility changes, so
            the first slide's heading is in the initial HTML for SEO. */}
        {slides.map((slide, i) => {
          const background = overlayBackground(slide);
          return (
            <div
              key={i}
              className={`block-hero__slide${i === current ? " is-active" : ""}`}
              aria-hidden={i === current ? undefined : true}
              role={many ? "group" : undefined}
              aria-roledescription={many ? "slide" : undefined}
              aria-label={many ? `${i + 1} of ${slides.length}` : undefined}
            >
              <div
                className="block-hero__bg"
                style={{ backgroundImage: `url('${slide.image.url}')` }}
              />
              {background && <div className="block-hero__overlay" style={{ background }} />}

              {(slide.heading || slide.subheading) && (
                <div className="block-hero__content">
                  {slide.heading &&
                    (i === 0 ? <h1>{slide.heading}</h1> : <h2>{slide.heading}</h2>)}
                  {slide.subheading && <p>{slide.subheading}</p>}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {many && (
        <>
          <button
            type="button"
            className="block-hero__arrow block-hero__arrow--prev"
            onClick={() => go(current - 1)}
            aria-label="Previous slide"
          >
            &#8249;
          </button>
          <button
            type="button"
            className="block-hero__arrow block-hero__arrow--next"
            onClick={() => go(current + 1)}
            aria-label="Next slide"
          >
            &#8250;
          </button>

          <div className="block-hero__dots" role="tablist" aria-label="Choose slide">
            {slides.map((_, i) => (
              <button
                key={i}
                type="button"
                role="tab"
                className={`block-hero__dot${i === current ? " is-active" : ""}`}
                aria-selected={i === current}
                aria-label={`Slide ${i + 1}`}
                onClick={() => go(i)}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}
