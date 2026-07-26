import type { BlockComponent } from "@/lib/tenants";

import CardGrid from "./CardGrid";
import ContactForm from "./ContactForm";
import DownloadsList from "./DownloadsList";
import Gallery from "./Gallery";
import HeroSlider from "./HeroSlider";
import RichText from "./RichText";
import Testimonial from "./Testimonial";

/**
 * Keys must match the block names in apps/pages/blocks.py PAGE_BUILDER_BLOCKS.
 * A tenant can override any of these; see lib/tenants.ts.
 */
export const defaultBlocks: Record<string, BlockComponent> = {
  hero_slider: HeroSlider,
  text: RichText,
  gallery: Gallery,
  card_grid: CardGrid,
  testimonial: Testimonial,
  contact_form: ContactForm,
  downloads_list: DownloadsList,
};
