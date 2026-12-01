"""Functional public-gradient diagnostics agree with ordinary per-example autograd."""
import unittest
import numpy as np
import torch

from src.baseline import make_model
from scripts.diagnose_reference_clipping import per_example_norms


class PublicReferenceClippingTests(unittest.TestCase):
    def test_joint_gradient_norm_and_chunking_match_direct_autograd(self):
        torch.manual_seed(285)
        model=make_model(3,[4,2]);model.eval()
        x=np.array([[1,2,-1],[-2,1,.5],[.2,-.3,1.5]],dtype=np.float32)
        y=np.array([1,0,1],dtype=np.float32)
        actual=per_example_norms(model,x,y,batch_size=2)
        expected=[]
        for row,label in zip(x,y):
            loss=torch.nn.functional.binary_cross_entropy_with_logits(model(torch.from_numpy(row)[None]).squeeze(),torch.tensor(label))
            grads=torch.autograd.grad(loss,tuple(model.parameters()))
            expected.append(torch.sqrt(sum(g.square().sum() for g in grads)).item())
        np.testing.assert_allclose(actual,expected,rtol=1e-6,atol=1e-7)


if __name__=='__main__':unittest.main()
