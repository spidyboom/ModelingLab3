import numpy as np
def check():
    rng=np.random.default_rng(2505)
    n=1010000
    gaps=rng.exponential(20,n)
    cases=[('Эрланг-2',.5,rng.gamma(2,5,n)),('Экспоненциальный',1,rng.exponential(10,n)),('Гиперэкспоненциальный',4,rng.exponential(np.where(rng.random(n)<1/7,40.,5.)))]
    for name,v2,times in cases:
        s=np.r_[0.,np.cumsum(times-gaps)]
        waits=(s-np.minimum.accumulate(s))[10001:]
        yield [name,5*(1+v2),float(waits.mean()),float(waits.mean()-5*(1+v2))]
if __name__=='__main__':print(list(check()))
