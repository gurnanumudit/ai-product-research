"use client";
import {useEffect} from 'react';
export function DatasetTabs(){useEffect(()=>{
 const root=document.querySelector('.escalationArticle');
 const tabs=Array.from(root?.querySelectorAll<HTMLButtonElement>('.dataset-tabs [role="tab"]')??[]);
 const select=(tab:HTMLButtonElement,focus=false)=>{for(const item of tabs){const active=item===tab;item.setAttribute('aria-selected',String(active));item.tabIndex=active?0:-1;const panel=document.getElementById(item.getAttribute('aria-controls')??'');if(panel)panel.hidden=!active;}if(focus)tab.focus();};
 const click=(event:Event)=>select(event.currentTarget as HTMLButtonElement);
 const key=(event:KeyboardEvent)=>{let i=tabs.indexOf(event.currentTarget as HTMLButtonElement);if(event.key==='ArrowRight')i=(i+1)%tabs.length;else if(event.key==='ArrowLeft')i=(i-1+tabs.length)%tabs.length;else if(event.key==='Home')i=0;else if(event.key==='End')i=tabs.length-1;else return;event.preventDefault();select(tabs[i],true);};
 for(const tab of tabs){tab.addEventListener('click',click);tab.addEventListener('keydown',key);}if(tabs.length)select(tabs[0]);
 return()=>{for(const tab of tabs){tab.removeEventListener('click',click);tab.removeEventListener('keydown',key);}};
},[]);return null;}
