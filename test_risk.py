"""Independent checks for the water envelope, random draws and energy conversion."""
from zambia_monte_carlo import *
import unittest
from scipy.optimize import linprog

class RiskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.p,cls.mo,cls.hr=load()

    def test_energy(self):
        self.assertEqual(hours(2028),8784)
        self.assertEqual(hours(2031),8760)
        self.assertEqual(hours(2032),8784)
        self.assertAlmostEqual(tonnes(self.c,2031,'target'),3e6)
        self.assertAlmostEqual(tonnes(self.c,2031,'hold'),930000)
        for y in YEAR:
            for key in DEMAND:
                i=5.03
                grid_mwh=(mine_mw(self.c,y,key,i)-mine_mw(self.c,y,'hold',i))*hours(y)
                self.assertAlmostEqual(grid_mwh*.936,(tonnes(self.c,y,key)-930000)*i,places=6)

    def test_water(self):
        cap,e,p=hydro_inputs(self.p,11.5,5,.8,.9,.5)
        np.testing.assert_allclose(e,[2484000,539000,5884200,2803500])
        self.assertAlmostEqual(cap.sum()-p,120)
        _,e2,_=hydro_inputs(self.p,11.5,5,.8,.9,0.)
        self.assertAlmostEqual(e.sum()-e2.sum(),738500)

    def test_fleet(self):
        self.assertAlmostEqual(nameplate(self.p),5533.5)
        for key in FLEET:
            self.assertEqual(additions(self.c,self.p,2027,key),(0.,0.))
        for key in FLEET[-2:]:
            self.assertEqual(sum(additions(self.c,self.p,2031,key))+nameplate(self.p),10000)
        self.assertEqual(additions(self.c,self.p,2031,'paced'),(1600,400))

    def test_relaxation_against_independent_hourly_program(self):
        # Explicit cell-by-cell LP. Each phase has station constraints, one
        # reserve limit and a nonnegative slack for every separate hour.
        rng=np.random.default_rng(6710)
        for j in range(30):
            H=13;N=4
            cap=rng.uniform(0,110,(N,));energy=cap*rng.uniform(.25,H+2,N)
            limit=cap.sum()*rng.uniform(.5,1)
            residual=rng.uniform(-200,420,H)
            x=rng.uniform(-10,100)
            room,k=envelope(residual[None,:],cap[None,:],energy[None,:],np.array([limit]))
            fast,gap=measure(room,k,[x])
            S=np.tile(np.eye(H),(1,N))
            B=np.repeat(np.eye(N),H,axis=1)
            A=np.vstack([np.c_[S,np.zeros((H,H))],np.c_[B,np.zeros((N,H))],np.c_[-S,-np.eye(H)]])
            b=np.r_[np.repeat(limit,H),energy,-residual-x]
            obj=np.r_[np.zeros(H*N),np.ones(H)]
            bounds=[(0,p) for p in cap for t in range(H)]+[(0,None)]*H
            opt=linprog(obj,A_ub=A,b_ub=b,bounds=bounds)
            self.assertTrue(opt.success)
            self.assertAlmostEqual(opt.fun,fast[0],places=7)
            firm=linprog(np.r_[np.zeros(H*N),1.],A_ub=np.c_[A[:,:N*H],np.r_[np.zeros(H+N),-np.ones(H)]],
                        b_ub=b,bounds=bounds[:H*N]+[(None,None)])
            self.assertTrue(firm.success)
            self.assertAlmostEqual(gap[0],firm.fun,places=7)

    def test_capacity_and_energy_separate(self):
        r,k=envelope(np.array([[0.,10.,0.]]),np.array([[5.]]),np.array([[15.]]),np.array([5.]))
        e,gap=measure(r,k,[0])
        self.assertAlmostEqual(e[0],5)
        self.assertAlmostEqual(gap[0],5)
        r,k=envelope(np.array([[8.,8.]]),np.array([[10.]]),np.array([[10.]]),np.array([10.]))
        e,gap=measure(r,k,[0])
        self.assertAlmostEqual(e[0],6)
        self.assertAlmostEqual(gap[0],3)

    def test_preserved_v2(self):
        cases,m,h=v2.load_inputs(HERE/'v2'/'zambia_dispatch_inputs_v2.xlsx')
        ref=pd.read_csv(HERE/'v2'/'reference_v2.csv').set_index('scenario')
        for key in ['Base_2027','Stress','Stress_solar','Solar_1300','Solar_1350','Both_rivers_dry','Stress_no_firm']:
            p=cases[key]
            f=v2.build_profiles(p,m,h,2027)
            self.assertLessEqual(full_screen(p,f),ref.loc[key,'shed']+.0001)
            if key in ['Base_2027','Stress','Stress_solar']:
                self.assertAlmostEqual(full_screen(p,f),ref.loc[key,'shed'],places=4)

    def test_fixed_seed_batch_and_pairing(self):
        c=dict(self.c,paths=17)
        r=one_year((c,self.p,self.mo,self.hr,2031,draws(c)[4],7))
        t=one_year((c,self.p,self.mo,self.hr,2031,draws(c)[4],15))
        for key in ['ens','need','peak','total']:
            np.testing.assert_allclose(r[key],t[key],rtol=0.,atol=1e-9)
        self.assertTrue((r['ens'][:,3]>=r['ens'][:,0]).all())
        self.assertTrue((r['ens'][0]>=r['ens'][1]).all())
        self.assertFalse(np.array_equal(draws(dict(c,seed=1))[4]['growth'],draws(c)[4]['growth']))
        np.testing.assert_array_equal(draws(c)[0]['intensity'],draws(c)[7]['intensity'])

    def test_distribution_endpoints(self):
        x=triangular(np.array([0.,.333333333333333,1.]),[3.,4.,6.])
        np.testing.assert_allclose(x,[3.,4.,6.])
        np.testing.assert_array_equal(triangular(x,[7.,7.,7.]),np.ones(3)*7.)
        self.assertEqual(interval(0,10000)[0],0)
        self.assertGreater(interval(10000,10000)[1],.99999)

if __name__=='__main__':unittest.main()
