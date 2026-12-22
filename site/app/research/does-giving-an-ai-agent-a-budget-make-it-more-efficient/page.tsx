import type { Metadata } from "next";
import { BudgetArticle } from "@/components/agent-budgets/article";
import { StructuredResearchData } from "@/components/article/structured-research-data";
import { localReview, publicOrigin } from "@/lib/research-release";

const title = "Does giving an AI agent a budget make it more efficient?";
const description = "A hard budget cut spending by 17% to 21%. On database questions, it also left Luna with 34 fewer correct answers and Sol with 23 fewer.";
const path = "/research/does-giving-an-ai-agent-a-budget-make-it-more-efficient";
const cover = "/research-assets/agent-budgets/budget-hero.png";
const url = publicOrigin + path;
const image = publicOrigin + cover;
const published = "2026-12-18";
const modified = "2026-12-22";

export const metadata: Metadata = {
  title, description, alternates: { canonical: url },
  robots: { index: !localReview, follow: !localReview },
  openGraph: {
    title, description, type: "article", url, publishedTime: published,
    modifiedTime: modified, authors: ["Mudit Gurnani"],
    images: [{ url: image, width: 1961, height: 802, type: "image/png",
      alt: "Two figures carrying their work. One stops at a barrier while the other reaches the delivery tray." }],
  },
  twitter: { card: "summary_large_image", title, description, images: [image] },
};

export default function Page() {
  return <>
    <StructuredResearchData title={title} description={description} path={path}
      image={cover} published={published} modified={modified} />
    <BudgetArticle />
  </>;
}
