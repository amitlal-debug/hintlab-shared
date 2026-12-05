"""Occupied viewer ports never require stopping an existing result portal."""
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import Mock, patch
from scripts.run_vpd9_exploratory import bind_result_server


class ResultPortTests(unittest.TestCase):
    def test_occupied_port_falls_back_without_touching_old_listener(self):
        with tempfile.TemporaryDirectory() as d, socket.socket() as old:
            old.bind(('127.0.0.1',0));old.listen()
            port=old.getsockname()[1]
            server=bind_result_server(Path(d)/'fixture.sqlite3',port)
            try:
                self.assertNotEqual(server.server_port,port)
                self.assertEqual(server.server_address[0],'127.0.0.1')
                with socket.create_connection(('127.0.0.1',port),timeout=1):
                    pass
            finally:
                server.server_close()

    def test_windows_exclusive_listener_error_uses_an_ephemeral_port(self):
        error=PermissionError('Windows exclusive listener conflict')
        error.winerror=10013
        fallback=Mock(server_port=23456)
        with patch('http.server.ThreadingHTTPServer', side_effect=[error,fallback]) as server:
            result=bind_result_server(Path('unused-fixture.sqlite3'),8791)
        self.assertIs(result,fallback)
        self.assertEqual(server.call_args_list[1].args[0],('127.0.0.1',0))

    def test_automatic_port_binds_without_precheck_race(self):
        with tempfile.TemporaryDirectory() as d:
            server=bind_result_server(Path(d)/'fixture.sqlite3',0)
            try:
                self.assertGreater(server.server_port,0)
            finally:
                server.server_close()


if __name__=='__main__':unittest.main()
