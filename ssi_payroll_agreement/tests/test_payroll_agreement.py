# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import Form, tagged


@tagged("post_install", "-at_install")
class TestPayrollAgreement(YamlTransactionCase):
    """Test payroll agreement master data, workflow, and inputs."""

    def test_payroll_agreement(self):
        """Run the payroll agreement YAML scenario suite."""
        self.run_yaml_scenario("test_data_payroll_agreement.yaml")

    def test_onchange_amount(self):
        """Assert ``amount`` on a single ``input_line_ids`` row via
        ``onchange_amount``.

        Pure Python — trigger P3 (L-06: o2m/m2m comparison is set-based,
        so a per-row assert like this one cannot be expressed in YAML).
        """
        input_type = self.env["payroll_agreement_input_type"].create(
            {
                "name": "Test Onchange Input Type",
                "code": "ONCHT001",
                "default_amount": 2500.0,
            }
        )
        agreement_type = self.env["payroll_agreement_type"].create(
            {
                "name": "Test Onchange Agreement Type",
                "code": "ONCHAT001",
            }
        )
        employee = self.env["hr.employee"].create({"name": "Test Onchange Employee PA"})
        salary_structure = self.env["hr.salary_structure"].create(
            {
                "name": "Test Onchange Salary Structure",
                "code": "ONCHSTR001",
            }
        )
        import datetime

        agreement = self.env["payroll_agreement"].create(
            {
                "employee_id": employee.id,
                "type_id": agreement_type.id,
                "salary_structure_id": salary_structure.id,
                "date": datetime.date.today(),
            }
        )
        form = Form(agreement)
        with form.input_line_ids.new() as line:
            line.input_type_id = input_type
            self.assertAlmostEqual(line.amount, 2500.0)

    def _create_input_line(self, code):
        """Create an agreement with a single input line.

        :param code: suffix keeping the fixture codes and names unique
        :return: the created ``payroll_agreement_input`` record
        """
        input_type = self.env["payroll_agreement_input_type"].create(
            {
                "name": "Test Label Input Type " + code,
                "code": "LBLT" + code,
            }
        )
        agreement_type = self.env["payroll_agreement_type"].create(
            {
                "name": "Test Label Agreement Type " + code,
                "code": "LBLAT" + code,
            }
        )
        employee = self.env["hr.employee"].create(
            {"name": "Test Label Employee " + code}
        )
        salary_structure = self.env["hr.salary_structure"].create(
            {
                "name": "Test Label Salary Structure " + code,
                "code": "LBLSTR" + code,
            }
        )
        agreement = self.env["payroll_agreement"].create(
            {
                "name": "PA-LABEL-" + code,
                "employee_id": employee.id,
                "type_id": agreement_type.id,
                "salary_structure_id": salary_structure.id,
                "date": "2026-01-01",
            }
        )
        return self.env["payroll_agreement_input"].create(
            {
                "payroll_agreement_id": agreement.id,
                "input_type_id": input_type.id,
            }
        )

    def test_input_line_display_name(self):
        """Assert the input line label joins agreement and input type.

        Pure Python — trigger P1 (L-01: the return value of
        ``name_get`` cannot be asserted in YAML).
        """
        line = self._create_input_line("001")
        expected = "%s - %s" % (
            line.payroll_agreement_id.name,
            line.input_type_id.name,
        )
        self.assertEqual(line.display_name, expected)

    def test_input_line_name_search(self):
        """Assert input lines are found by input type or agreement name.

        Pure Python — trigger P1 (L-01: the return value of
        ``name_search`` cannot be asserted in YAML).
        """
        line = self._create_input_line("002")
        line_model = self.env["payroll_agreement_input"]
        for term in (line.input_type_id.name, line.payroll_agreement_id.name):
            found = [res[0] for res in line_model.name_search(term)]
            self.assertIn(line.id, found)
        self.assertEqual(line_model.name_search("zz-no-such-line-zz"), [])
