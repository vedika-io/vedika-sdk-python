import unittest
from unittest.mock import MagicMock
from vedika.client import VastuOperation, VedikaClient

class VastuRulesTransport(unittest.TestCase):
    def test_version_and_receipt_transport(self):
        client = VedikaClient(api_key="vk_test")
        client._request = MagicMock(return_value={"success": True})
        body = {"fromVersion": "vastu-rules-2026-10-04", "toVersion": "vastu-rules-2026-10-18", "input": {"rooms": [{"name": "living", "zone": "CENTER"}]}}
        client.vastu_compare_versions(body, idempotency_key="comparison-retry")
        client._request.assert_called_with("POST", "/v2/astrology/vastu/plan/compare-versions", data=body, idempotency_key="comparison-retry")
        client.vastu_rule_versions()
        client._request.assert_called_with("GET", "/v2/astrology/vastu/rules/versions")
        token = {"token": "test.receipt.signature", "input": {"rooms": []}}
        client.vastu_verify_receipt(token)
        client._request.assert_called_with("POST", "/v2/astrology/vastu/receipt/verify", data=token)

    def test_generic_calls_use_the_method_of_the_operation_contract(self):
        client = VedikaClient(api_key="vk_test")
        client._request = MagicMock(return_value={"success": True})
        url = "/v2/astrology/vastu/rules/versions"
        client.vastu("rules/versions", {})
        client._request.assert_called_with("GET", url, params={}, idempotency_key=None)
        client.vastu_operation(VastuOperation.RULES_VERSIONS)
        client._request.assert_called_with("GET", url, params={}, idempotency_key=None)
        for path, contract in client.VASTU_OPERATION_CONTRACTS.items():
            client.vastu(path.replace("{id}", "vjob_" + "a" * 32), {})
            expected = "POST" if contract["method"] == "POST" else "GET"
            self.assertEqual(client._request.call_args.args[0], expected, path)
