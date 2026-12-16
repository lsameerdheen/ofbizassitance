import sys
sys.path.insert(0, 'skills/testing/ofbiz-shipment/tests')
from test_scenarios import test_clean_shipment_scenario_has_no_violation
test_clean_shipment_scenario_has_no_violation()
print('Test passed')