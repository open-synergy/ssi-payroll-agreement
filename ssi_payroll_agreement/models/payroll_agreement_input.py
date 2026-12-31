# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl-3.0-standalone.html).

from odoo import api, fields, models
from odoo.osv import expression


class PayrollAgreementInput(models.Model):
    """
    One input amount line of a ``payroll_agreement``, keyed by a
    ``payroll_agreement_input_type``. Read from salary rule Python
    code via ``aggr_inputs.sum(code)`` (see
    ``HrPayslip._get_base_localdict``).
    """

    _name = "payroll_agreement_input"

    _description = "Payroll Agreement Input"

    payroll_agreement_id = fields.Many2one(
        string="Payroll Agreement",
        comodel_name="payroll_agreement",
        required=True,
        ondelete="cascade",
    )
    input_type_id = fields.Many2one(
        string="Input Type",
        comodel_name="payroll_agreement_input_type",
        required=True,
        ondelete="restrict",
    )
    amount = fields.Float(
        string="Amount",
        required=True,
        default=0.0,
    )

    def name_get(self):
        """Label each line with its agreement and input type.

        The model has no ``name`` field, so the default label would be
        the technical ``model,id`` pair.

        :return: list of ``(id, label)`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.payroll_agreement_id.name or "/",
                record.input_type_id.name,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search lines by agreement name or input type name.

        Empty searches and negative operators are delegated to the
        parent implementation.

        :param name: text typed by the user
        :param args: extra search domain
        :param operator: comparison operator
        :param limit: maximum number of ids returned
        :param name_get_uid: user id used to check access rights
        :return: ids of the matching lines
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            ("payroll_agreement_id.name", operator, name),
            ("input_type_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.onchange("input_type_id")
    def onchange_amount(self):
        """Set ``amount`` from the selected input type's default.

        Overwrites ``amount`` with ``input_type_id.default_amount`` only
        when ``input_type_id`` is set.
        """
        if self.input_type_id:
            self.amount = self.input_type_id.default_amount
