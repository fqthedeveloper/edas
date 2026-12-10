from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from clients.models import Client
from companies.models import Company
from products.models import Product
from templatesapp.models import Template, TemplateField
from .models import Document, DocumentValue


class DocumentListSearchTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(username='search-user', password='test-password')
		self.client.force_login(self.user)

		company = Company.objects.create(
			name='Search Company', address='', email='search@example.com', phone='123'
		)
		template = Template.objects.create(
			company=company,
			name='Search Template',
			html_layout='',
			docx_template='search-template.docx',
		)
		client = Client.objects.create(
			company=company,
			name='Northwind Testing',
			address='',
			email='',
			phone='',
			contact_person='',
		)
		product = Product.objects.create(company=company, name='Test Filter')
		self.document = Document.objects.create(
			client=client,
			product=product,
			template=template,
			document_number='AFPL/2026-27/123',
			created_by=self.user,
			form_data={},
		)
		po_field = TemplateField.objects.create(
			template=template,
			field_name='client_po_no',
			label='Client PO No',
			field_type='text',
			order=1,
		)
		DocumentValue.objects.create(document=self.document, field=po_field, value='PO-9876')

	def test_one_search_box_matches_client_tc_and_po_terms(self):
		response = self.client.get(reverse('document_list'), {
			'search': 'northwind, AFPL/2026-27/123, PO-9876',
		})

		self.assertEqual(response.status_code, 200)
		self.assertEqual(list(response.context['documents']), [self.document])

	def test_search_all_matches_po_number(self):
		response = self.client.get(reverse('document_list'), {'search': 'PO-9876'})

		self.assertEqual(response.status_code, 200)
		self.assertEqual(list(response.context['documents']), [self.document])

	def test_search_matches_po_only_in_form_data(self):
		document = Document.objects.create(
			client=self.document.client,
			product=self.document.product,
			template=self.document.template,
			document_number='AFPL/2026-27/124',
			created_by=self.user,
			form_data={'po_reference': 'AFT/2026-27/044/AP/R1'},
		)

		response = self.client.get(reverse('document_list'), {
			'search': 'AFT/2026-27/044/AP/R1',
		})

		self.assertEqual(response.status_code, 200)
		self.assertEqual(list(response.context['documents']), [document])

	def test_exact_issue_date_filter(self):
		response = self.client.get(reverse('document_list'), {
			'search': self.document.created_at.date().isoformat(),
		})

		self.assertEqual(response.status_code, 200)
		self.assertEqual(list(response.context['documents']), [self.document])
