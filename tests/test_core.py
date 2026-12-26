import unittest
import numpy as np
from when.core import detector_D,detector_C,oracle,Q

class TestCore(unittest.TestCase):
 def test_null_no_strict(self):
  x=np.array([[0,Q//2],[Q//4,Q//2],[3*Q//4,Q//2]],dtype=np.uint64)
  self.assertFalse(detector_D(x,0)[0]); self.assertFalse(oracle(x,0)[0])
  self.assertFalse(detector_C(x,0)[0])
 def test_random_agreement(self):
  rng=np.random.default_rng(2)
  for e in (-.25,0,.25,.5,1):
   for n in range(1,8):
    x=rng.integers(0,Q,size=(n,2),dtype=np.uint64)
    self.assertEqual(detector_D(x,e)[0],oracle(x,e)[0])
    self.assertEqual(detector_C(x,e)[0],oracle(x,e)[0])

if __name__=='__main__': unittest.main()
