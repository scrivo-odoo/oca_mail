from lxml import etree

from odoo.tests.common import TransactionCase
from odoo.tools.safe_eval import safe_eval


class TestFollowerPickerOffer(TransactionCase):
    """What the follower picker offers: an employee yes, a non-employee no."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        employees = cls.env["res.partner.category"].create({"name": "Employees"})
        # The general key, as on production: no key of its own for res.partner.
        cls.env["ir.config_parameter"].sudo().set_str(
            "mail_restrict_follower_selection.domain",
            "[('category_id.name', '=', 'Employees')]",
        )
        cls.employee = cls.env["res.partner"].create(
            {"name": "Employee", "category_id": [(6, 0, employees.ids)]}
        )
        cls.outsider = cls.env["res.partner"].create({"name": "Outsider"})

    def _offered(self):
        """Partners the picker's domain lets through, as the form view declares it."""
        view = (
            self.env["mail.followers.edit"]
            .with_context(restrict_follower_res_model_view_ref="res.partner")
            .get_view(view_type="form")
        )
        (field,) = etree.fromstring(view["arch"]).xpath('//field[@name="partner_ids"]')
        self.domain_in_view = field.get("domain")
        domain = safe_eval(self.domain_in_view)
        return self.env["res.partner"].search(
            [("id", "in", (self.employee + self.outsider).ids)] + domain
        )

    def test_employee_can_be_picked(self):
        self.assertIn(self.employee, self._offered(), self.domain_in_view)

    def test_non_employee_cannot_be_picked(self):
        self.assertNotIn(self.outsider, self._offered(), self.domain_in_view)
