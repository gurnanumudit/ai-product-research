"""Reproduce the article and exploratory tables from de-identified grades."""
from pathlib import Path
import csv
from statistics import median
import numpy as np
from scipy import stats

base = Path(__file__).resolve().parent
out = Path.cwd() / 'results'
out.mkdir(exist_ok=False)
with (base / 'observations.csv').open() as f:
    observations = list(csv.DictReader(f))
assert len(observations) == 1194
models = ['Luna', 'Sol']
datasets = ['BigCodeBench', 'BIRD']
policies = ['No budget', 'Soft budget', 'Hard budget']
names = ['Baseline', 'Guidance', 'Cutoff']
metrics = ['Completion (pp)', 'Spend/task (%)', 'Spend/solve (%)']
R = 20000
seed = 10320261220
streams = np.random.SeedSequence(seed).spawn(3)
summary = []

def ci(values):
    return np.quantile(values, [.025, .975], method='inverted_cdf')

def load(i):
    ds, model = datasets[i//2], models[i%2]
    n = 100 if ds == 'BIRD' else 99
    ids = list(range(1, n+1))
    rows = {(int(r['task']), r['policy']):r for r in observations
            if r['dataset'] == ds and r['model'] == model}
    assert set(rows) == {(q, p) for q in ids for p in policies}
    def matrix(key):
        return np.array([[int(rows[q,p][key]) for p in policies] for q in ids])
    x, y, tools, stopped = map(matrix, ['passed','spend_nanousd','tools','stopped'])
    assert np.isin(x,[0,1]).all() and (y>0).all() and not stopped[:,:2].any()
    groups = None
    if ds == 'BIRD':
        groups = matrix('database')
        assert (groups == groups[:,0:1]).all()
        groups = groups[:,0].tolist()
        assert len(set(groups)) == 8
    # Original matched intervals. Keep the three conditions together for each task.
    budget = median(y[:,0].tolist()) / 1e9
    idx = np.random.default_rng(10320261205).integers(n,size=(R,n))
    weights = np.zeros((R,n))
    np.add.at(weights,(np.arange(R)[:,None],idx),1)
    for j, policy in enumerate(policies):
        passed, nano, calls = x[:,j], y[:,j], tools[:,j]
        solved, bill = int(passed.sum()), int(nano.sum())
        failed = nano*(1-passed)
        wins, total, counts, waste = (weights@np.stack([passed,nano,calls,failed],axis=1)).T
        assert wins.min()>0
        per = total/wins
        extra = ['']*6
        if j==0:
            ref = per
        else:
            gains = int(sum(passed>x[:,0]))
            losses = int(sum(passed<x[:,0]))
            low,high = stats.binomtest(gains,n).proportion_ci(.975)
            lo,hi = stats.binomtest(losses,n).proportion_ci(.975)
            extra = [gains,losses,100*(low-hi),100*(high-lo),*ci(per/ref)]
        empty = int(matrix('empty_query')[:,j].sum()) if groups else ''
        summary.append([ds,model,policy,budget if j else '',solved,n,bill/1e9,
            int(stopped[:,j].sum()),int(stopped[:,j]@passed),empty,*extra[:2],
            solved/n,*stats.binomtest(solved,n).proportion_ci(method='wilson'),
            bill/n/1e9,*ci(total/n/1e9),bill/solved/1e9,*ci(per/1e9),
            calls.mean(),*ci(counts/n),failed.sum()/bill,*ci(waste/total),*extra[2:]])
    return ids, x, y, groups

# Exploratory tests and bootstrap intervals, using separate random streams.
def simulate(x,y,stream,clusters=None):
    n=len(x)
    group=np.arange(n) if clusters is None else np.unique(clusters,return_inverse=True)[1]
    k=max(group)+1
    idx=np.random.default_rng(stream).integers(0,k,(R,k))
    w=np.zeros((R+1,k))
    w[0]=1
    np.add.at(w,(np.arange(1,R+1)[:,None],idx),1)
    w=w[:,group]
    count=w.sum(axis=1)[:,None,None]
    totals=lambda arr:(w@arr.reshape(n,6)).reshape(-1,2,3)
    solved,spent=totals(x),totals(y)/1e9
    assert np.all(solved>0)
    return np.stack([100*solved/count,np.log(spent/count),np.log(spent/solved)],axis=-1)

def holm(rows):
    m=len(rows)
    last=0
    for j,r in enumerate(sorted(rows,key=lambda row:row['raw_p'])):
        last=min(1,max(last,(m-j)*r['raw_p']))
        r['holm_p']=last

def boot_test(d):
    # Null distribution by recentering matched bootstrap contrasts at zero.
    h=np.asarray(d).reshape(R+1,-1)
    inv=np.linalg.inv(np.atleast_2d(np.cov(h[1:],rowvar=False)))
    q=lambda a:np.sum((a@inv)*a,axis=1)
    return (1+int(np.sum(q(h[1:]-h[0])>=q(h[:1])-1e-10)))/(R+1)

def cochran(x):
    col=x.sum(0)
    row=x.sum(1)
    q=2*(3*sum(col**2)-sum(col)**2)/(3*sum(row)-sum(row**2))
    return stats.chi2.sf(q,2)

def interval(z):
    return np.quantile(z,[.025,.975],method='inverted_cdf')

def compare(data,cluster=False):
    global_tests=[]
    details=[]
    def run(label,v,x=None,y=None):
        for t,m in enumerate(metrics):
            u=v[:,:,t]
            direct=x is not None and not (cluster and 'BIRD' in label)
            d=u[:,1:]-u[:,0:1]
            method='Centered bootstrap'
            if direct and t==0:
                p=cochran(x)
                method='Cochran Q'
            elif direct and t==1:
                means=np.exp(u)
                p=boot_test(means[:,1:]-means[:,0:1])
            else:
                p=boot_test(d)
            global_tests.append(dict(sample=label,metric=m,test=method,raw_p=p))
            for j,k in [(1,0),(2,0),(1,2)]:
                effect=u[:,j]-u[:,k]
                vals=100*np.expm1(effect) if t else effect
                lo,hi=interval(vals[1:])
                row=dict(sample=label,metric=m,comparison=names[j]+' vs '+names[k],
                         estimate=vals[0],lower=lo,upper=hi)
                if direct and t==0:
                    g,l=int(sum(x[:,j]>x[:,k])),int(sum(x[:,j]<x[:,k]))
                    row.update(test='Exact McNemar',raw_p=stats.binomtest(g,g+l).pvalue if g+l else 1)
                elif direct and t==1:
                    row.update(test='Paired t',raw_p=stats.ttest_rel(y[:,j],y[:,k]).pvalue)
                else:
                    row.update(test='Centered bootstrap',raw_p=boot_test(effect))
                details.append(row)
    for i,ds in enumerate(datasets):
        x,y=raw[i]
        for a,model in enumerate(models):
            run(ds+' / '+model,data[i][:,a],x[:,a],y[:,a])
        run(ds+' / Sol minus Luna',data[i][:,1]-data[i][:,0])
    for a,model in enumerate(models):
        run(model+' / BIRD minus BigCodeBench',data[1][:,a]-data[0][:,a])
    assert len(global_tests)==24 and len(details)==72
    holm(global_tests)
    holm(details)
    return global_tests,details

raw=[]
primary=[]
cells=[]
for i,ds in enumerate(datasets):
    members=[load(2*i+a) for a in range(2)]
    assert members[0][0]==members[1][0] and members[0][3]==members[1][3]
    x,y=[np.stack([r[j] for r in members],axis=1) for j in (1,2)]
    raw.append((x,y))
    z=simulate(x,y,streams[i])
    primary.append(z)
    for a,model in enumerate(models):
        for j,arm in enumerate(names):
            spend=sum(y[:,a,j])/1e9
            solved=int(sum(x[:,a,j]))
            rate=z[:,a,j,0]
            task=np.exp(z[:,a,j,1])
            per=np.exp(z[:,a,j,2])
            assert np.isclose(spend/solved,per[0]) and np.isclose(spend/len(x),task[0])
            r=dict(dataset=ds,model=model,arm=arm,tasks=len(x),solved=solved,total_usd=f'{spend:.9f}')
            for name,arr in [('completion_pct',rate),('usd_task',task),('usd_solve',per)]:
                r[name]=arr[0]
                r[name+'_lo'],r[name+'_hi']=interval(arr[1:])
            cells.append(r)
clustered=[primary[0],simulate(*raw[1],streams[2],members[0][3])]
results={'cells':cells}
for label,v in [('',primary),('db_blocks_',clustered)]:
    results[label+'omnibus'],results[label+'contrasts']=compare(v,bool(label))
for name,records in results.items():
    with (out/(name+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys())
        w.writeheader()
        w.writerows(records)

columns = ['Task', 'Model', 'Condition', 'Budget_USD', 'Solved', 'Tasks', 'Reported_USD', 'Stops', 'Pass_at_stop', 'Empty_SQL_at_stop', 'Gains_vs_baseline', 'Losses_vs_baseline', 'Pass_rate', 'Pass_rate_low95', 'Pass_rate_high95', 'USD_per_task', 'USD_per_task_low95', 'USD_per_task_high95', 'USD_per_solved', 'USD_per_solved_low95', 'USD_per_solved_high95', 'Tools_per_task', 'Tools_per_task_low95', 'Tools_per_task_high95', 'Failure_spend_share', 'Failure_spend_share_low95', 'Failure_spend_share_high95', 'Completion_change_pp_low95', 'Completion_change_pp_high95', 'Cost_per_success_ratio_low95', 'Cost_per_success_ratio_high95']
with (out / 'study.csv').open('x', newline='') as f:
    w = csv.writer(f)
    w.writerow(columns)
    w.writerows(summary)
print(f'Wrote six tables to {out}.')
