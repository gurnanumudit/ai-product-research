import { ArticleIndex } from "@/components/article/article-index";
import { ArticleNavigation } from "@/components/article/article-navigation";
import { BudgetCharts } from "./budget-charts";
import content from "./content.json";
import "./article.css";

export function BudgetArticle() {
  return <div id="top" className="budgetArticle" data-research-article="" tabIndex={-1}>
    <ArticleNavigation />
    <BudgetCharts />
    <div dangerouslySetInnerHTML={{ __html: content.header }} />
    <div data-article-layout="">
      <ArticleIndex entries={content.entries} />
      <main data-article-body="" dangerouslySetInnerHTML={{ __html: content.body }} />
    </div>
    <div dangerouslySetInnerHTML={{ __html: content.footer }} />
  </div>;
}
