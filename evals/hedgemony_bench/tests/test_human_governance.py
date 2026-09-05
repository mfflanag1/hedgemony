import json
from pathlib import Path
import unittest

from hedgemony_bench.human_governance import (
    build_governance_audit,
    governance_template,
    validate_governance,
)


PACKAGE_ROOT = Path(__file__).parents[1]


def completed_governance():
    config = governance_template()
    config["oversight"] = {
        "status": "not-federally-covered-owner-ethics-review",
        "determination_reference_recorded_privately": True,
    }
    config["study_contact_channel_configured"] = True
    config["compensation"] = {
        "model": "uncompensated-volunteer",
        "amount": 0,
        "currency": None,
    }
    config["data_management"]["retention_days"] = 365
    config["external_recruitment_authorized"] = True
    return config


class HumanGovernanceTests(unittest.TestCase):
    def test_public_template_and_audit_rebuild_exactly(self):
        recorded_template = json.loads(
            (PACKAGE_ROOT / "HUMAN_RESEARCH_GOVERNANCE_TEMPLATE.json").read_text()
        )
        recorded_audit = json.loads(
            (PACKAGE_ROOT / "HUMAN_GOVERNANCE_AUDIT.json").read_text()
        )
        self.assertEqual(recorded_template, governance_template())
        self.assertEqual(recorded_audit, build_governance_audit())
        self.assertFalse(recorded_audit["governance_gate_closed"])
        self.assertFalse(recorded_audit["external_recruitment_authorized"])

    def test_owner_completed_private_record_closes_machine_gate(self):
        receipt = validate_governance(completed_governance())
        self.assertTrue(receipt["governance_gate_closed"])
        self.assertEqual(len(receipt["governance_record_sha256"]), 64)

    def test_pending_or_self_inconsistent_governance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "oversight status"):
            validate_governance(governance_template())
        config = completed_governance()
        config["compensation"]["amount"] = 10
        with self.assertRaisesRegex(ValueError, "amount zero"):
            validate_governance(config)


if __name__ == "__main__":
    unittest.main()
