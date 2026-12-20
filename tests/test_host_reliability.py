import hashlib
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pi = load_module("pi", "DuinoCoin_RaspberryPi_I2C_Master/raspi_i2c_master.py")
with patch.dict(sys.modules, {"serial": types.ModuleType("serial")}):
    pc = load_module("pc", "DuinoCoin_PC_I2C_Bridge_Experimental/pc_i2c_bridge.py")


class HostReliabilityTests(unittest.TestCase):
    def test_bridge_closes_pool_even_after_success_or_timeout(self):
        cfg = pc.DEFAULTS.copy()
        bridge = Mock()
        bridge.send_job.return_value = True
        for result in ("5,1000,DUCOID", ""):
            bridge.read_result.return_value = result
            with patch.object(pc, "DuinoClient") as factory:
                client = factory.return_value
                client.request_job.return_value = "a,b,1"
                pc.serve_slave(cfg, bridge, 1)
                client.close.assert_called_once()

    def test_partial_pool_response_is_not_a_complete_line(self):
        sock = Mock()
        sock.recv.side_effect = [b"G", b""]
        with self.assertRaises(ConnectionError):
            pc.socket_readline(sock)

    def test_pi_waits_for_busy_slave(self):
        bus = pi.I2CBus.__new__(pi.I2CBus)
        bus.bus = Mock()
        bus.bus.read_byte.side_effect = list(b"\n\n5,1000,DUCOID\n")
        with patch.object(pi.time, "sleep"):
            self.assertEqual(bus.read_line(1), "5,1000,DUCOID")

    def test_pi_does_not_return_partial_result(self):
        bus = pi.I2CBus.__new__(pi.I2CBus)
        bus.bus = Mock()
        bus.bus.read_byte.return_value = ord("5")
        self.assertEqual(bus.read_line(1), "")

    def test_zero_workers_means_auto_and_zero_nonce_is_valid(self):
        with patch.object(pi.os, "cpu_count", return_value=4):
            self.assertEqual(pi.local_worker_count({"local_mining_processes": 0}), 4)
            self.assertEqual(pi.local_worker_count({"use_all_cores": False}), 1)
            self.assertEqual(pi.local_worker_count({"local_mining_processes": 2}), 2)
        expected = hashlib.sha1(b"abc0").hexdigest()
        self.assertEqual(pi.hash_job("abc", expected, 2, 0)[0], 0)
        self.assertIsNone(pi.hash_job("abc", "0" * 40, 2, 0)[0])

    def test_bridge_waits_for_configured_read_timeout(self):
        bridge = pc.Bridge.__new__(pc.Bridge)
        bridge.serial = Mock()
        bridge.serial.timeout = 10
        bridge.serial.readline.return_value = b"DATA,5,1000,DUCOID\n"
        self.assertEqual(bridge.read_result(1, 15000), "5,1000,DUCOID")
        self.assertEqual(bridge.serial.timeout, 10)


if __name__ == "__main__":
    unittest.main()
