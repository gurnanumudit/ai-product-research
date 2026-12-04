import {ArticleIndex} from '@/components/article/article-index';
import {ArticleNavigation} from '@/components/article/article-navigation';
import {DatasetTabs} from './dataset-tabs';
import content from './content.json';
import './article.css';
const entries=[{"id": "question", "title": "When should we ask a stronger model?"}, {"id": "learning", "title": "Two ways to decide when to escalate"}, {"id": "strategy", "title": "Developing the rules on MultiHiertt"}, {"id": "test", "title": "Could escalation match Sol\u2019s answer quality?"}, {"id": "cost", "title": "What did each correct answer cost?"}, {"id": "takeaway", "title": "What makes escalation worthwhile?"}, {"id": "appendix", "title": "Appendix"}];
export function EscalationArticle(){return <div className="escalationArticle" data-research-article=""><ArticleNavigation/><DatasetTabs/><div dangerouslySetInnerHTML={{__html:content.header}}/><div data-article-layout=""><ArticleIndex entries={entries}/><main data-article-body="" dangerouslySetInnerHTML={{__html:content.body}}/></div><div dangerouslySetInnerHTML={{__html:content.footer}}/></div>;}
