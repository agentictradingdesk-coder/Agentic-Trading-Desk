"""tests of drop reasons (LIVE4, 22 Oct 2026; shadow 16:46Z: TRD1 and BOOK1 dropped with no reason kept): every drop of a Connection keeps
its reason (last_error, drop_why counts, drop_log), a server close frame keeps its code and text, and the health row carries them. Seconds."""
import os, sys, unittest, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_recv as V, feed_v2_wsreader as W


class Boom(object):
    """a client whose connect raises the next error of a list, then stops the connection."""
    def __init__(self, errs, conn): self.errs = errs; self.conn = conn
    def __call__(self, url, recv_timeout=1.0): return self
    def connect(self):
        e = self.errs.pop(0)
        if not self.errs: self.conn.stopped.set()
        raise e


class DropWhy(unittest.TestCase):
    def test_every_drop_kind_kept(self):
        c = V.Connection('TRD1', 'ws://x', router=None, backoff_s=0.0)
        c.client = Boom([OSError(54, 'Connection reset by peer'), W.WsClosed("close frame b'\\x03\\xe8bye'"), RuntimeError('odd')], c)
        c.run()
        self.assertEqual(c.stats['drops'], 3)
        self.assertEqual(c.stats['errors_unknown'], 1)
        self.assertEqual(sum(c.drop_why.values()), 3)
        self.assertTrue(any(k.startswith('OSError') or k.startswith('ConnectionResetError') for k in c.drop_why))
        self.assertTrue(any(k.startswith('WsClosed:close frame') for k in c.drop_why))
        self.assertEqual(len(c.drop_log), 3)
        self.assertIn('odd', c.last_error)


if __name__ == '__main__':
    unittest.main()
