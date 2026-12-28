"""Negative controls for the timing contract. Run after collecting phase data."""
import unittest
import phase_cost as p

class Protocol(unittest.TestCase):
    def setUp(self):
        self.pair=p.load()
        self.trace=self.pair[1][1][1][4][0][1]
    def reject(self):
        with self.assertRaises(AssertionError):
            p.verify(self.pair)
    def test_reference(self):
        p.verify(self.pair)
    def test_cell_timer_as_checker(self):
        next(x for x in self.trace if x[0]=='matched')[2]+=100
        self.reject()
    def test_omitted_prepared_answer(self):
        next(x for x in self.trace if x[0]=='matched')[2]=0
        self.reject()
    def test_changed_edit(self):
        self.pair[0][1][2][3]='wrong input'
        self.reject()
    def test_lost_order(self):
        self.pair[1][1].pop()
        self.reject()
    def test_changed_request(self):
        next(x for x in self.trace if x[0]=='whole')[0]='pieces'
        self.reject()
    def test_wrong_checker(self):
        next(x for x in self.trace if x[0]=='b0e')[0]='bZ$'
        self.reject()

if __name__=='__main__':unittest.main()
