import copy
import unittest
from contract_watch import compare, limitations

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.old = {'openapi': '3.0.3', 'paths': {'/orders': {'get': {'responses': {'200': {'description': 'ok'}}}}}}
    def test_removed_operation(self):
        new = copy.deepcopy(self.old)
        new['paths']['/orders'] = {'post': {}}
        self.assertEqual(compare(self.old, new)[0]['kind'], 'operation_removed')
    def test_required_parameter_changed(self):
        new = copy.deepcopy(self.old)
        new['paths']['/orders']['parameters'] = [{'in': 'query', 'name': 'tenant', 'required': True}]
        self.assertEqual(compare(self.old, new)[0]['kind'], 'required_parameter_added')
    def test_operation_overrides_path_parameter(self):
        self.old['paths']['/orders']['parameters'] = [{'in': 'query', 'name': 'limit', 'required': True}]
        self.old['paths']['/orders']['get']['parameters'] = [{'in': 'query', 'name': 'limit', 'required': False}]
        new = copy.deepcopy(self.old)
        new['paths']['/orders']['get']['parameters'][0]['required'] = True
        self.assertEqual(len(compare(self.old, new)), 1)
    def test_addition_is_nonbreaking(self):
        new = copy.deepcopy(self.old)
        new['paths']['/health'] = {'get': {}}
        self.assertEqual(compare(self.old, new), [])
    def test_unresolved_reference_is_reported(self):
        self.assertEqual(limitations({'x': {'$ref': '#/a'}}), ['/x'])
    def test_invalid_version(self):
        with self.assertRaises(ValueError): compare({}, self.old)

if __name__ == '__main__': unittest.main()
