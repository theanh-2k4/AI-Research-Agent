
import unittest
from importlib.metadata import version


class TestEnvironment(unittest.TestCase):

    def test_required_libraries_import(self):
        import langgraph
        import openai
        import tavily
        import pydantic
        import streamlit

        self.assertIsNotNone(langgraph)
        self.assertIsNotNone(openai)
        self.assertIsNotNone(tavily)
        self.assertIsNotNone(pydantic)
        self.assertIsNotNone(streamlit)

    def test_library_versions(self):
        packages = [
            "langgraph",
            "openai",
            "tavily-python",
            "pydantic",
            "streamlit"
        ]

        for package in packages:
            package_version = version(package)
            self.assertTrue(package_version)

            print(f"{package}: {package_version}")


if __name__ == "__main__":
    unittest.main()
