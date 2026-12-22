'use client';

import { useEffect } from 'react';

export function BudgetCharts() {
  useEffect(() => {
    const root = document.querySelector('.budgetArticle');
    if (!root) return;
    const controller = new AbortController();
    function listen(target, type, handler, options = {}) {
      const settings = options === true ? {capture:true} : options;
      target.addEventListener(type, handler, {...settings, signal: controller.signal});
    }
    // Keyboard and fragment access to appendix tables.
    function focusTarget() {
      const item = document.getElementById(location.hash.slice(1));
      if (!item || !root.contains(item)) return;
      const target = item.matches('details') ? item.querySelector('summary') : item;
      target?.focus({preventScroll:true});
    }
    listen(root, 'click', e => {
      if (e.target.closest('a[href^="#"]') && !e.ctrlKey && !e.metaKey && !e.shiftKey)
        queueMicrotask(focusTarget);
    });
    listen(window, 'hashchange', focusTarget);
    focusTarget();
    let before=[];
    listen(window,'beforeprint',()=>{
     before=[...root.querySelectorAll('details:not([open])')];before.forEach(d=>d.open=true);
    
    });
    listen(window,'afterprint',()=>{before.forEach(d=>d.open=false)})
    function sizeTables(){
     for(const box of root.querySelectorAll('.scroll')){
      const wide=box.scrollWidth>box.clientWidth+1;
      box.classList.toggle('wide',wide);
      box.tabIndex=wide?0:-1;
     }
    }
    const observer=new ResizeObserver(sizeTables);
    root.querySelectorAll('.scroll').forEach(el=>observer.observe(el));
    listen(document,'toggle',sizeTables,true);
    sizeTables();
    ;for(const chartID of ['scores','prices']){
     const fig=document.getElementById(chartID);
     const picker=fig.querySelector('.switch');
     const buttons=Array.from(picker.children);
     const status=fig.querySelector('[role=status]');
     function update(active,announce=true){
      for(const btn of buttons){
       const on=active===btn;
       btn.setAttribute('aria-pressed',String(on));
       const view=document.getElementById(btn.getAttribute('aria-controls'));
       view.hidden=!on;
       if(on&&announce)status.textContent=btn.textContent+'. '+view.querySelector('.readout').textContent;
      }
     }
     buttons.forEach((btn,i)=>{
      listen(btn,'click',()=>update(btn));
      listen(btn,'keydown',e=>{
       let next;
       if(e.key==='ArrowLeft')next=(i+buttons.length-1)%buttons.length;
       else if(e.key==='ArrowRight')next=(i+1)%buttons.length;
       else if(e.key==='Home')next=0;
       else if(e.key==='End')next=buttons.length-1;
       else return;
       e.preventDefault();
       buttons[next].focus({preventScroll:true});
       update(buttons[next]);
      });
     });
     update(buttons[0],false);
     picker.hidden=false;
    }
    ;(()=>{
     const toggles=[...root.querySelectorAll('.pv-toggle')];
     const values=root.querySelectorAll('.pv,.pv-help');
     for(const input of toggles){
      input.parentElement.hidden=false;
      input.checked=false;
      listen(input,'change',()=>{
       const top=input.getBoundingClientRect().top;
       for(const toggle of toggles)toggle.checked=input.checked;
       values.forEach(el=>{el.hidden=!input.checked});
       const offset=input.getBoundingClientRect().top-top;
       if(Math.abs(offset)>1)window.scrollBy({top:offset,behavior:'instant'});
      });
     }
    })();
    ;(()=>{
     const tip=document.getElementById('sig-tip');
     let current=null, pinned=false, timer;
     controller.signal.addEventListener('abort',()=>close());
     function close(){
      clearTimeout(timer);
      if(current)current.setAttribute('aria-expanded','false');
      current=null; pinned=false; tip.hidden=true;
     }
     function place(){
      if(!current)return;
      const r=current.getBoundingClientRect();
      if(!current.getClientRects().length||r.bottom<0||r.top>=innerHeight){close();return}
      const {width,height}=tip.getBoundingClientRect();
      const left=Math.max(12,Math.min(r.left+r.width/2-width/2,document.documentElement.clientWidth-width-12));
      const top=r.bottom+height+20<innerHeight?r.bottom+6:r.top-height-6;
      tip.style.left=left+'px';tip.style.top=Math.max(12,Math.min(innerHeight-height-12,top))+'px';
     }
     function show(btn){
      clearTimeout(timer);
      if(current===btn)return;
      close();
      current=btn;
      const d=btn.dataset, put=(name,value)=>tip.querySelector('.sig-'+name).textContent=value;
      put('context',d.title+' vs no budget');
      put('heading',btn.textContent);
      tip.querySelector('.sig-heading').classList.toggle('good',btn.classList.contains('sig'));
      put('metric',d.label);put('change',d.diff);put('raw',d.rawText);put('adj',d.adjText);
      btn.setAttribute('aria-expanded','true');
      tip.hidden=false;place();
     }
     function leave(){
      clearTimeout(timer);
      if(!pinned)timer=setTimeout(()=>{if(!pinned&&document.activeElement!==current)close()},160);
     }
     listen(tip,'pointerenter',()=>clearTimeout(timer));
     listen(tip,'pointerleave',leave);
     for(const btn of root.querySelectorAll('button.pv')){
      listen(btn,'pointerenter',e=>{if(e.pointerType==='mouse'&&!pinned)show(btn)});
      listen(btn,'pointerleave',leave);
      listen(btn,'focus',()=>{if(btn.matches(':focus-visible'))show(btn)});
      listen(btn,'blur',()=>{if(btn===current&&!tip.matches(':hover'))close()});
      listen(btn,'click',()=>{
       if(pinned&&current===btn){close();return}
       show(btn); pinned=true;
      });
     }
     listen(document,'keydown',e=>{if(e.key==='Escape')close()});
     listen(document,'pointerdown',e=>{if(current&&!tip.contains(e.target)&&!current.contains(e.target))close()});
     listen(document,'change',e=>{if(e.target.matches('.pv-toggle'))close()});
     listen(document,'click',e=>{if(e.target.closest('.switch'))close()});
     listen(window,'scroll',place,{passive:true,capture:true});
     listen(window,'resize',place);
     listen(window,'beforeprint',close);
    })();
    return () => {
      observer.disconnect();
      controller.abort();
    };
  }, []);
  return null;
}
