import asyncio
import importlib
import unittest
from unittest.mock import MagicMock, patch


class EntrypointsTest(unittest.TestCase):
    def test_mcp_registers_current_create_and_full_update_contracts(self):
        with patch("data.mongo_repository.MongoClient", return_value=MagicMock()):
            module = importlib.import_module("presentation.mcp.orchestrator")
        tools = asyncio.run(module.mcp.list_tools())
        creates = [tool for tool in tools if tool.name.startswith("crear_")]
        updates = [tool for tool in tools if tool.name.startswith("actualizar_")]
        listings = [tool for tool in tools if tool.name.startswith("listar_")]
        self.assertEqual(len(tools), 79)
        self.assertEqual(len(creates), 12)
        self.assertEqual(len(updates), 12)
        self.assertEqual(len(listings), 12)
        for tool in creates:
            with self.subTest(tool=tool.name):
                self.assertEqual(set(tool.parameters["properties"]), {"dto"})
                self.assertIn("dto", tool.parameters["required"])
        for tool in updates:
            with self.subTest(tool=tool.name):
                self.assertIn("dto", tool.parameters["required"])
                self.assertEqual(len(tool.parameters["required"]), 2)

        for tool in listings:
            with self.subTest(tool=tool.name):
                properties = tool.parameters["properties"]
                self.assertEqual(set(properties), {"limit", "offset"})
                self.assertEqual(properties["limit"]["default"], 100)
                self.assertEqual(properties["offset"]["default"], 0)
                self.assertFalse(tool.parameters.get("required"))


if __name__ == "__main__":
    unittest.main()
