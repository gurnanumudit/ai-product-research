import type {Metadata} from 'next';
import {EscalationArticle} from '@/components/escalation/article';
import {StructuredResearchData} from '@/components/article/structured-research-data';
import {localReview,publicOrigin} from '@/lib/research-release';
const title='When is AI escalation worth the cost?';
const description='Part 3: source checks improved Luna’s answers, but escalation saved model-use cost only on HiTab. A comparison across HiTab, DataBench and DSBench.';
const path='/research/when-is-ai-escalation-worth-the-cost';
const cover='/research-assets/escalation-costs/escalation-hero-v1.png';
const url=`${publicOrigin}${path}`;const image=`${publicOrigin}${cover}`;
export const metadata:Metadata={title,description,robots:{index:!localReview,follow:!localReview},alternates:{canonical:url},openGraph:{title,description,type:'article',url,publishedTime:'2026-12-04',modifiedTime:'2026-12-04',authors:['Mudit Gurnani'],images:[{url:image,width:1960,height:803,type:'image/png',alt:'A small analyst, an AI checking desk and a stronger analyst, with the cost of checking shown alongside'}]},twitter:{card:'summary_large_image',title,description,images:[image]}};
export default function Page(){return <><StructuredResearchData title={title} description={description} path={path} image={cover} published="2026-12-04"/><EscalationArticle/></>;}
